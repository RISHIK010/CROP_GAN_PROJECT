@echo off
REM Crop Leaf DCGAN - GitHub Deployment Script
REM This script automates deployment to GitHub

echo.
echo ╔════════════════════════════════════════════════════════════════╗
echo ║     🚀 Crop Leaf DCGAN - GitHub Deployment Script 🚀          ║
echo ╚════════════════════════════════════════════════════════════════╝
echo.

REM Check if git is installed
git --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Git is not installed!
    echo Please install Git from: https://git-scm.com/download/win
    pause
    exit /b 1
)

echo ✅ Git is installed
echo.

REM Check if we're in a git repository
git status >nul 2>&1
if errorlevel 1 (
    echo ⚠️ Not a git repository yet. Initializing...
    git init
    echo ✅ Git repository initialized
    echo.
)

REM Configure git
echo 📝 Configuring Git...
for /f "tokens=*" %%A in ('git config user.name') do set GIT_USER=%%A
for /f "tokens=*" %%A in ('git config user.email') do set GIT_EMAIL=%%A

if "%GIT_USER%"=="" (
    echo Enter your GitHub username:
    set /p GIT_USER=^> 
    git config --global user.name "%GIT_USER%"
)

if "%GIT_EMAIL%"=="" (
    echo Enter your GitHub email:
    set /p GIT_EMAIL=^> 
    git config --global user.email "%GIT_EMAIL%"
)

echo ✅ Git configured as: %GIT_USER% (%GIT_EMAIL%)
echo.

REM Check remote
git remote get-url origin >nul 2>&1
if errorlevel 1 (
    echo ⚠️ No remote repository set!
    echo.
    echo Enter your GitHub repository URL:
    echo Example: https://github.com/YOUR_USERNAME/crop-leaf-dcgan.git
    set /p REPO_URL=^> 
    
    git remote add origin %REPO_URL%
    echo ✅ Remote added: %REPO_URL%
    echo.
) else (
    for /f "tokens=*" %%A in ('git remote get-url origin') do set REPO_URL=%%A
    echo ✅ Remote repository: %REPO_URL%
    echo.
)

REM Add files
echo 📦 Adding all files...
git add .
echo ✅ Files added to staging

REM Check if there are changes
git diff-index --quiet --cached HEAD
if errorlevel 1 (
    echo.
    echo 💬 Enter commit message:
    set /p COMMIT_MSG=^> 
    if "%COMMIT_MSG%"=="" set COMMIT_MSG=Update: Crop Leaf DCGAN deployment
    
    git commit -m "%COMMIT_MSG%"
    echo ✅ Commit created
    echo.
) else (
    echo ⚠️ No changes to commit
    echo.
)

REM Check for main branch
git rev-parse --verify main >nul 2>&1
if errorlevel 1 (
    echo 🔄 Creating main branch...
    git branch -M main
    echo ✅ Main branch created
    echo.
)

REM Push to GitHub
echo 🚀 Pushing to GitHub...
git push -u origin main
if errorlevel 1 (
    echo.
    echo ❌ Push failed! Common issues:
    echo    1. Check your repository URL
    echo    2. Verify your credentials
    echo    3. Make sure your GitHub token/SSH key is set up
    echo.
    echo For help, see: GITHUB_DEPLOYMENT.md
    pause
    exit /b 1
)

echo.
echo ╔════════════════════════════════════════════════════════════════╗
echo ║              ✅ Deployment Successful! ✅                      ║
echo ╚════════════════════════════════════════════════════════════════╝
echo.
echo 📍 Repository: %REPO_URL%
echo 🌐 View online: %REPO_URL:git=%/tree/main
echo.
echo 📚 Next steps:
echo    1. Visit your repository on GitHub
echo    2. Update the README with your details
echo    3. Enable GitHub Pages for documentation (optional)
echo    4. Set up GitHub Actions for CI/CD (optional)
echo.
pause
