param(
    [string]$GitHubUsername = "Kondurukavya123",
    [string]$RepoName = "Demand_Forecasting_Project",
    [string]$RemoteUrl = ""
)

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host "Git is not installed or not available in this terminal." -ForegroundColor Red
    Write-Host "Please install Git first: https://git-scm.com/downloads"
    exit 1
}

if (-not $RemoteUrl) {
    $RemoteUrl = "https://github.com/$GitHubUsername/$RepoName.git"
}

Write-Host "Initializing Git repository..." -ForegroundColor Cyan
git init

git add .

git commit -m "Initial commit: demand forecasting engine, outputs, and Power BI docs"

git branch -M main

git remote add origin $RemoteUrl

Write-Host "Repository initialized. To push to GitHub, ensure the remote repository exists and then run:" -ForegroundColor Green
Write-Host "git push -u origin main"

Write-Host "If the remote doesn't exist, create it on GitHub first, then run the push command." -ForegroundColor Yellow
