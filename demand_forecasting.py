"""Customer demand forecasting and inventory optimization pipeline.

This script trains and tunes time-series models, generates next-week forecasts
for each store-item combination, and converts those forecasts into inventory
recommendations that can be used in Power BI dashboards.
"""

from __future__ import annotations

import logging
import pickle
import sys
import warnings
from dataclasses import dataclass
from datetime import timedelta
from pathlib import Path
from statistics import NormalDist
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import RandomizedSearchCV, TimeSeriesSplit
from sqlalchemy import create_engine, text
from xgboost import XGBRegressor

warnings.filterwarnings("ignore")


@dataclass(frozen=True)
class ForecastConfig:
    horizon_days: int = 7
    lead_time_days: int = 7
    service_level: float = 0.95
    annual_holding_rate: float = 0.25
    ordering_cost: float = 50.0
    cv_splits: int = 5
    tuning_iterations: int = 12
    random_state: int = 42


BASE_PATH = Path(__file__).resolve().parent
DATA_PATH = BASE_PATH / "retail_sales.csv"
MODELS_PATH = BASE_PATH / "models"
OUTPUTS_PATH = BASE_PATH / "outputs"
DATABASE_PATH = BASE_PATH / "database"
MODEL_FILE = MODELS_PATH / "best_model.pkl"
DB_PATH = DATABASE_PATH / "retail.db"
LOG_FILE = BASE_PATH / "forecasting.log"

REQUIRED_COLUMNS = ["date", "store_id", "item_id", "sales", "price", "promo", "weekday", "month"]
NUMERIC_FEATURES = [
    "price",
    "promo",
    "weekday",
    "month",
    "year",
    "day",
    "week",
    "is_weekend",
    "lag_1",
    "lag_7",
    "rolling_7",
    "rolling_30",
]
CATEGORICAL_FEATURES = ["store_id", "item_id"]


def ensure_directories() -> None:
    MODELS_PATH.mkdir(exist_ok=True)
    OUTPUTS_PATH.mkdir(exist_ok=True)
    DATABASE_PATH.mkdir(exist_ok=True)


def setup_logging() -> logging.Logger:
    logger = logging.getLogger("demand_forecasting")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    file_handler = logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8")
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    return logger


logger = setup_logging()
ensure_directories()


def load_data() -> pd.DataFrame:
    logger.info("Loading data from %s", DATA_PATH)
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Data file not found: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)
    logger.info("Loaded %s rows and %s columns", df.shape[0], df.shape[1])
    logger.info("Columns: %s", list(df.columns))
    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    logger.info("Validating and cleaning input data")

    missing_columns = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    if df.empty:
        raise ValueError("Dataset is empty")

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date", "store_id", "item_id", "sales"])
    df = df.drop_duplicates().sort_values(["store_id", "item_id", "date"]).reset_index(drop=True)

    numeric_columns = ["sales", "price", "promo", "weekday", "month"]
    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")
        if df[column].isnull().any():
            df[column] = df[column].fillna(df[column].median())

    df["promo"] = df["promo"].round().astype(int)
    df["weekday"] = df["weekday"].round().astype(int)
    df["month"] = df["month"].round().astype(int)

    logger.info("Cleaned data shape: %s", df.shape)
    return df


def perform_eda(df: pd.DataFrame) -> None:
    logger.info("Running exploratory data checks")
    logger.info("Total sales: %.2f", df["sales"].sum())
    logger.info("Average sales: %.2f", df["sales"].mean())

    top_items = df.groupby("item_id")["sales"].sum().sort_values(ascending=False).head(10)
    for rank, (item_id, sales) in enumerate(top_items.items(), start=1):
        logger.info("Top item %s: %s -> %.2f", rank, item_id, sales)

    monthly_summary = df.assign(month_period=df["date"].dt.to_period("M")).groupby("month_period")["sales"].agg(["sum", "mean", "count"])
    for period, row in monthly_summary.iterrows():
        logger.info("%s: total=%.2f mean=%.2f records=%s", period, row["sum"], row["mean"], int(row["count"]))


def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy().sort_values(["store_id", "item_id", "date"]).reset_index(drop=True)
    df["year"] = df["date"].dt.year
    df["day"] = df["date"].dt.day
    df["week"] = df["date"].dt.isocalendar().week.astype(int)
    df["is_weekend"] = df["date"].dt.dayofweek.isin([5, 6]).astype(int)

    group = df.groupby(["store_id", "item_id"], group_keys=False)
    df["lag_1"] = group["sales"].shift(1)
    df["lag_7"] = group["sales"].shift(7)
    df["rolling_7"] = group["sales"].transform(lambda series: series.shift(1).rolling(7, min_periods=1).mean())
    df["rolling_30"] = group["sales"].transform(lambda series: series.shift(1).rolling(30, min_periods=1).mean())

    return df


def prepare_feature_matrix(df: pd.DataFrame, feature_columns: List[str] | None = None) -> Tuple[pd.DataFrame, List[str]]:
    model_frame = df[NUMERIC_FEATURES + CATEGORICAL_FEATURES].copy()
    model_frame = pd.get_dummies(model_frame, columns=CATEGORICAL_FEATURES, drop_first=False)

    if feature_columns is not None:
        model_frame = model_frame.reindex(columns=feature_columns, fill_value=0)
        return model_frame, feature_columns

    return model_frame, list(model_frame.columns)


def time_based_split(df: pd.DataFrame, test_size: float = 0.2) -> Tuple[pd.DataFrame, pd.DataFrame]:
    unique_dates = np.array(sorted(df["date"].unique()))
    if len(unique_dates) < 2:
        raise ValueError("Not enough unique dates for a time-based split")

    split_index = max(1, int(len(unique_dates) * (1 - test_size)))
    split_index = min(split_index, len(unique_dates) - 1)
    cutoff_date = pd.Timestamp(unique_dates[split_index - 1])

    train_df = df[df["date"] <= cutoff_date].copy()
    test_df = df[df["date"] > cutoff_date].copy()
    logger.info("Train rows: %s | Test rows: %s | Cutoff date: %s", len(train_df), len(test_df), cutoff_date.date())
    return train_df, test_df


def tune_model(model, param_distributions: Dict[str, List], X_train: pd.DataFrame, y_train: pd.Series, config: ForecastConfig) -> RandomizedSearchCV:
    tscv = TimeSeriesSplit(n_splits=config.cv_splits)
    search = RandomizedSearchCV(
        estimator=model,
        param_distributions=param_distributions,
        n_iter=min(config.tuning_iterations, int(np.prod([len(values) for values in param_distributions.values()]))),
        scoring="neg_root_mean_squared_error",
        cv=tscv,
        random_state=config.random_state,
        n_jobs=-1,
        verbose=0,
    )
    search.fit(X_train, y_train)
    return search


def train_and_tune_models(X_train: pd.DataFrame, y_train: pd.Series, config: ForecastConfig) -> Tuple[Dict[str, object], pd.DataFrame, Dict[str, Dict[str, object]]]:
    results = []
    best_params: Dict[str, Dict[str, object]] = {}
    models: Dict[str, object] = {}

    rf_model = RandomForestRegressor(random_state=config.random_state, n_jobs=-1)
    rf_params = {
        "n_estimators": [200, 300, 400],
        "max_depth": [8, 12, 15, None],
        "min_samples_split": [2, 5, 10],
        "min_samples_leaf": [1, 2, 4],
        "max_features": ["sqrt", 0.7, 1.0],
    }

    xgb_model = XGBRegressor(
        objective="reg:squarederror",
        random_state=config.random_state,
        n_jobs=-1,
        tree_method="hist",
        verbosity=0,
    )
    xgb_params = {
        "n_estimators": [200, 300, 400, 500],
        "learning_rate": [0.03, 0.05, 0.1],
        "max_depth": [4, 6, 8],
        "subsample": [0.8, 1.0],
        "colsample_bytree": [0.8, 1.0],
        "min_child_weight": [1, 3, 5],
        "gamma": [0.0, 0.1, 0.2],
        "reg_alpha": [0.0, 0.1, 0.5],
        "reg_lambda": [1.0, 1.5, 2.0],
    }

    for model_name, estimator, params in [("rf", rf_model, rf_params), ("xgb", xgb_model, xgb_params)]:
        logger.info("Tuning %s with time-series cross-validation", model_name.upper())
        search = tune_model(estimator, params, X_train, y_train, config)
        models[model_name] = search.best_estimator_
        best_params[model_name] = search.best_params_
        results.append(
            {
                "model": model_name.upper(),
                "best_cv_rmse": float(-search.best_score_),
                "best_params": search.best_params_,
            }
        )
        logger.info("%s best CV RMSE: %.4f", model_name.upper(), -search.best_score_)
        logger.info("%s best params: %s", model_name.upper(), search.best_params_)

    return models, pd.DataFrame(results), best_params


def evaluate_models(models: Dict[str, object], X_test: pd.DataFrame, y_test: pd.Series, meta_df: pd.DataFrame) -> Tuple[str, pd.DataFrame, pd.DataFrame, float]:
    rows = []
    prediction_frames = []
    best_model_name = None
    best_rmse = float("inf")

    for model_name, model in models.items():
        predictions = model.predict(X_test)
        residuals = y_test.values - predictions
        rmse = float(np.sqrt(mean_squared_error(y_test, predictions)))
        mae = float(mean_absolute_error(y_test, predictions))
        r2 = float(r2_score(y_test, predictions))
        mape = float(np.mean(np.abs(residuals / np.maximum(np.abs(y_test.values), 1e-9))) * 100)
        accuracy = float(max(0.0, 100.0 - mape))

        rows.append(
            {
                "model": model_name.upper(),
                "holdout_r2": r2,
                "holdout_mae": mae,
                "holdout_rmse": rmse,
                "holdout_mape": mape,
                "forecast_accuracy_pct": accuracy,
            }
        )

        prediction_frame = meta_df.copy().reset_index(drop=True)
        prediction_frame["model"] = model_name.upper()
        prediction_frame["actual_sales"] = y_test.values
        prediction_frame["predicted_sales"] = predictions
        prediction_frame["error"] = residuals
        prediction_frame["abs_error"] = np.abs(residuals)
        prediction_frame["percent_error"] = np.abs(residuals / np.maximum(np.abs(y_test.values), 1e-9)) * 100
        prediction_frames.append(prediction_frame)

        logger.info(
            "%s holdout metrics -> R2: %.4f | MAE: %.2f | RMSE: %.2f | MAPE: %.2f%%",
            model_name.upper(),
            r2,
            mae,
            rmse,
            mape,
        )

        if rmse < best_rmse:
            best_rmse = rmse
            best_model_name = model_name

    metrics_df = pd.DataFrame(rows).sort_values("holdout_rmse").reset_index(drop=True)
    prediction_df = pd.concat(prediction_frames, ignore_index=True)
    assert best_model_name is not None
    return best_model_name, metrics_df, prediction_df, best_rmse


def save_model(model, feature_columns: List[str], best_model_name: str, best_params: Dict[str, object]) -> None:
    payload = {
        "model_name": best_model_name.upper(),
        "model": model,
        "feature_columns": feature_columns,
        "best_params": best_params,
    }
    with open(MODEL_FILE, "wb") as file_handle:
        pickle.dump(payload, file_handle)
    logger.info("Saved best model to %s", MODEL_FILE)


def generate_feature_importance(model, feature_columns: List[str]) -> pd.DataFrame:
    if not hasattr(model, "feature_importances_"):
        return pd.DataFrame(columns=["feature", "importance"])

    importance_df = pd.DataFrame(
        {
            "feature": feature_columns,
            "importance": model.feature_importances_,
        }
    ).sort_values("importance", ascending=False).reset_index(drop=True)
    return importance_df


def recursive_forecast_group(group_df: pd.DataFrame, model, feature_columns: List[str], horizon_days: int) -> pd.DataFrame:
    group_history = group_df.sort_values("date").copy().reset_index(drop=True)
    predictions = []
    last_date = group_history["date"].max()

    for step in range(1, horizon_days + 1):
        forecast_date = last_date + timedelta(days=step)
        trailing_window = group_history.tail(30)
        recent_sales = group_history["sales"].tail(7)
        recent_promo = trailing_window["promo"].tail(7)
        promo_value = int(round(recent_promo.mean())) if not recent_promo.empty else 0

        future_row = pd.DataFrame(
            [
                {
                    "store_id": group_history["store_id"].iloc[0],
                    "item_id": group_history["item_id"].iloc[0],
                    "date": forecast_date,
                    "price": float(trailing_window["price"].iloc[-1]),
                    "promo": promo_value,
                    "weekday": int(forecast_date.dayofweek + 1),
                    "month": int(forecast_date.month),
                    "year": int(forecast_date.year),
                    "day": int(forecast_date.day),
                    "week": int(forecast_date.isocalendar().week),
                    "is_weekend": int(forecast_date.dayofweek >= 5),
                    "lag_1": float(group_history["sales"].iloc[-1]),
                    "lag_7": float(group_history["sales"].iloc[-7]) if len(group_history) >= 7 else float(group_history["sales"].mean()),
                    "rolling_7": float(recent_sales.mean()) if not recent_sales.empty else float(group_history["sales"].mean()),
                    "rolling_30": float(trailing_window["sales"].mean()),
                }
            ]
        )

        future_matrix, _ = prepare_feature_matrix(future_row, feature_columns)
        forecast_value = float(model.predict(future_matrix)[0])
        forecast_value = max(forecast_value, 0.0)

        future_row["predicted_sales"] = forecast_value
        group_history = pd.concat([group_history, future_row.drop(columns=["predicted_sales"])], ignore_index=True)
        predictions.append(
            {
                "date": forecast_date,
                "store_id": future_row["store_id"].iloc[0],
                "item_id": future_row["item_id"].iloc[0],
                "predicted_sales": forecast_value,
                "price": future_row["price"].iloc[0],
                "promo": future_row["promo"].iloc[0],
            }
        )

    return pd.DataFrame(predictions)


def forecast_next_week(df: pd.DataFrame, model, feature_columns: List[str], config: ForecastConfig) -> pd.DataFrame:
    forecasts = []
    for (store_id, item_id), group_df in df.groupby(["store_id", "item_id"]):
        group_forecast = recursive_forecast_group(group_df, model, feature_columns, config.horizon_days)
        group_forecast["store_id"] = store_id
        group_forecast["item_id"] = item_id
        forecasts.append(group_forecast)

    forecast_df = pd.concat(forecasts, ignore_index=True)
    forecast_df["forecast_period"] = f"next_{config.horizon_days}_days"
    return forecast_df


def build_inventory_recommendations(df: pd.DataFrame, forecast_df: pd.DataFrame, residual_rmse: float, config: ForecastConfig) -> pd.DataFrame:
    z_score = NormalDist().inv_cdf(config.service_level)
    residual_std = max(residual_rmse, 1e-6)

    weekly_forecasts = forecast_df.groupby(["store_id", "item_id"], as_index=False)["predicted_sales"].sum()
    weekly_forecasts = weekly_forecasts.rename(columns={"predicted_sales": "forecast_next_7_days"})

    historical = df.groupby(["store_id", "item_id"]).agg(
        avg_daily_demand=("sales", "mean"),
        avg_price=("price", "mean"),
        historical_annual_demand=("sales", lambda series: float(series.mean() * 365)),
        sales_volatility=("sales", "std"),
    ).reset_index()

    recommendations = weekly_forecasts.merge(historical, on=["store_id", "item_id"], how="left")
    recommendations["avg_daily_demand"] = recommendations["avg_daily_demand"].fillna(0)
    recommendations["avg_price"] = recommendations["avg_price"].fillna(df["price"].mean())
    recommendations["historical_annual_demand"] = recommendations["historical_annual_demand"].fillna(recommendations["forecast_next_7_days"] * 52)
    recommendations["sales_volatility"] = recommendations["sales_volatility"].fillna(0)

    recommendations["lead_time_demand"] = recommendations["avg_daily_demand"] * config.lead_time_days
    recommendations["safety_stock"] = z_score * residual_std * np.sqrt(config.lead_time_days)
    holding_cost = np.maximum(recommendations["avg_price"] * config.annual_holding_rate, 1e-6)
    recommendations["eoq"] = np.sqrt((2 * recommendations["historical_annual_demand"] * config.ordering_cost) / holding_cost)
    recommendations["eoq"] = np.nan_to_num(recommendations["eoq"], nan=0.0, posinf=0.0, neginf=0.0)

    recommendations["reorder_point"] = recommendations["lead_time_demand"] + recommendations["safety_stock"]
    recommendations["recommended_order_qty"] = np.maximum(recommendations["eoq"], 0)
    recommendations["recommended_stock_level"] = recommendations["reorder_point"] + recommendations["recommended_order_qty"]
    recommendations["days_of_supply"] = np.where(
        recommendations["avg_daily_demand"] > 0,
        recommendations["recommended_order_qty"] / recommendations["avg_daily_demand"],
        np.nan,
    )
    recommendations["stockout_gap"] = np.maximum(recommendations["forecast_next_7_days"] - recommendations["recommended_order_qty"], 0)
    recommendations["stockout_risk_flag"] = recommendations["days_of_supply"] < config.lead_time_days
    recommendations["stockout_risk_score"] = np.clip(1 - (recommendations["days_of_supply"] / config.lead_time_days), 0, 1).fillna(0)

    return recommendations.sort_values(["stockout_risk_score", "stockout_gap"], ascending=False).reset_index(drop=True)


def save_outputs(
    holdout_predictions: pd.DataFrame,
    feature_importance: pd.DataFrame,
    model_metrics: pd.DataFrame,
    forecast_df: pd.DataFrame,
    inventory_df: pd.DataFrame,
) -> None:
    outputs = {
        OUTPUTS_PATH / "holdout_forecasts.csv": holdout_predictions,
        OUTPUTS_PATH / "feature_importance.csv": feature_importance,
        OUTPUTS_PATH / "model_metrics.csv": model_metrics,
        OUTPUTS_PATH / "next_week_forecasts.csv": forecast_df,
        OUTPUTS_PATH / "inventory_recommendations.csv": inventory_df,
        OUTPUTS_PATH / "powerbi_dashboard_data.csv": inventory_df,
    }

    for path, frame in outputs.items():
        frame.to_csv(path, index=False)
        logger.info("Saved %s", path)


def load_to_sqlite(cleaned_df: pd.DataFrame, holdout_predictions: pd.DataFrame, forecast_df: pd.DataFrame, inventory_df: pd.DataFrame) -> None:
    engine = create_engine(f"sqlite:///{DB_PATH}")
    cleaned_df.to_sql("retail_sales_cleaned", con=engine, if_exists="replace", index=False)
    holdout_predictions.to_sql("holdout_forecasts", con=engine, if_exists="replace", index=False)
    forecast_df.to_sql("next_week_forecasts", con=engine, if_exists="replace", index=False)
    inventory_df.to_sql("inventory_recommendations", con=engine, if_exists="replace", index=False)

    with engine.connect() as connection:
        for table_name in ["retail_sales_cleaned", "holdout_forecasts", "next_week_forecasts", "inventory_recommendations"]:
            row_count = connection.execute(text(f"SELECT COUNT(*) FROM {table_name}")).scalar_one()
            logger.info("SQLite table %s rows: %s", table_name, row_count)


def fit_best_model_on_full_data(df: pd.DataFrame, best_model_name: str, best_params: Dict[str, object], feature_columns: List[str], config: ForecastConfig):
    X_full, _ = prepare_feature_matrix(df, feature_columns)
    y_full = df["sales"]

    if best_model_name == "rf":
        model = RandomForestRegressor(random_state=config.random_state, n_jobs=-1, **best_params)
    else:
        model = XGBRegressor(
            objective="reg:squarederror",
            random_state=config.random_state,
            n_jobs=-1,
            tree_method="hist",
            verbosity=0,
            **best_params,
        )

    model.fit(X_full, y_full)
    return model


def main() -> bool:
    config = ForecastConfig()

    try:
        logger.info("=" * 90)
        logger.info("CUSTOMER DEMAND FORECASTING AND INVENTORY OPTIMIZATION STARTING")
        logger.info("=" * 90)

        raw_df = load_data()
        cleaned_df = clean_data(raw_df)
        perform_eda(cleaned_df)

        featured_df = add_time_features(cleaned_df)
        model_ready_df = featured_df.dropna(subset=["lag_1", "lag_7", "rolling_7", "rolling_30"]).copy().reset_index(drop=True)

        train_df, test_df = time_based_split(model_ready_df, test_size=0.2)
        X_train, feature_columns = prepare_feature_matrix(train_df)
        X_test, _ = prepare_feature_matrix(test_df, feature_columns)
        y_train = train_df["sales"]
        y_test = test_df["sales"]

        tuned_models, tuning_metrics, best_params = train_and_tune_models(X_train, y_train, config)
        best_model_name, evaluation_metrics, holdout_predictions, best_rmse = evaluate_models(
            tuned_models,
            X_test,
            y_test,
            test_df[["date", "store_id", "item_id"]].reset_index(drop=True),
        )

        final_model = fit_best_model_on_full_data(model_ready_df, best_model_name, best_params[best_model_name], feature_columns, config)
        save_model(final_model, feature_columns, best_model_name, best_params[best_model_name])

        feature_importance = generate_feature_importance(final_model, feature_columns)
        next_week_forecasts = forecast_next_week(model_ready_df, final_model, feature_columns, config)
        inventory_recommendations = build_inventory_recommendations(model_ready_df, next_week_forecasts, best_rmse, config)

        combined_metrics = tuning_metrics.merge(evaluation_metrics, on="model", how="left").sort_values("holdout_rmse").reset_index(drop=True)
        combined_metrics["selected_model"] = combined_metrics["model"] == best_model_name.upper()

        save_outputs(holdout_predictions, feature_importance, combined_metrics, next_week_forecasts, inventory_recommendations)
        load_to_sqlite(model_ready_df, holdout_predictions, next_week_forecasts, inventory_recommendations)

        logger.info("=" * 90)
        logger.info("BEST MODEL: %s", best_model_name.upper())
        logger.info("NEXT-WEEK STOCKOUT RISK ITEMS: %s", int(inventory_recommendations["stockout_risk_flag"].sum()))
        logger.info("TOP AT-RISK ITEMS:")
        for _, row in inventory_recommendations.head(10).iterrows():
            logger.info(
                "%s | %s | forecast=%.2f | reorder_point=%.2f | eoq=%.2f | risk=%.2f",
                row["store_id"],
                row["item_id"],
                row["forecast_next_7_days"],
                row["reorder_point"],
                row["eoq"],
                row["stockout_risk_score"],
            )
        logger.info("=" * 90)
        logger.info("PIPELINE COMPLETED SUCCESSFULLY")
        logger.info("=" * 90)
        return True

    except Exception as exc:
        logger.exception("Pipeline failed: %s", exc)
        return False


if __name__ == "__main__":
    sys.exit(0 if main() else 1)