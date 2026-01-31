# Crop Leaf DCGAN - GitHub Deployment Script (PowerShell)
# Run with: powershell -ExecutionPolicy Bypass -File deploy_github.ps1

Write-Host ""
Write-Host "╔════════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║     🚀 Crop Leaf DCGAN - GitHub Deployment Script 🚀          ║" -ForegroundColor Green
Write-Host "╚════════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

# Check if git is installed
try {
    $gitVersion = git --version
    Write-Host "✅ Git is installed: $gitVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Git is not installed!" -ForegroundColor Red
    Write-Host "Please install Git from: https://git-scm.com/download/win" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""

# Check if we're in a git repository
try {
    git status | Out-Null
} catch {
    Write-Host "⚠️ Not a git repository yet. Initializing..." -ForegroundColor Yellow
    git init
    Write-Host "✅ Git repository initialized" -ForegroundColor Green
    Write-Host ""
}

# Configure git
Write-Host "📝 Configuring Git..." -ForegroundColor Cyan
$gitUser = git config user.name
$gitEmail = git config user.email

if ([string]::IsNullOrEmpty($gitUser)) {
    $gitUser = Read-Host "Enter your GitHub username"
    git config --global user.name $gitUser
}

if ([string]::IsNullOrEmpty($gitEmail)) {
    $gitEmail = Read-Host "Enter your GitHub email"
    git config --global user.email $gitEmail
}

Write-Host "✅ Git configured as: $gitUser ($gitEmail)" -ForegroundColor Green
Write-Host ""

# Check remote
$remoteUrl = git remote get-url origin 2>$null
if ([string]::IsNullOrEmpty($remoteUrl)) {
    Write-Host "⚠️ No remote repository set!" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Enter your GitHub repository URL:" -ForegroundColor Yellow
    Write-Host "Example: https://github.com/YOUR_USERNAME/crop-leaf-dcgan.git" -ForegroundColor Gray
    $remoteUrl = Read-Host "> "
    
    git remote add origin $remoteUrl
    Write-Host "✅ Remote added: $remoteUrl" -ForegroundColor Green
    Write-Host ""
} else {
    Write-Host "✅ Remote repository: $remoteUrl" -ForegroundColor Green
    Write-Host ""
}

# Add files
Write-Host "📦 Adding all files..." -ForegroundColor Cyan
git add .
Write-Host "✅ Files added to staging" -ForegroundColor Green

# Check if there are changes
$hasChanges = git diff-index --quiet --cached HEAD 2>$null; $?
if ($hasChanges) {
    Write-Host ""
    $commitMsg = Read-Host "💬 Enter commit message (default: 'Update: Crop Leaf DCGAN deployment')"
    if ([string]::IsNullOrEmpty($commitMsg)) {
        $commitMsg = "Update: Crop Leaf DCGAN deployment"
    }
    
    git commit -m $commitMsg
    Write-Host "✅ Commit created" -ForegroundColor Green
    Write-Host ""
} else {
    Write-Host "⚠️ No changes to commit" -ForegroundColor Yellow
    Write-Host ""
}

# Check for main branch
git rev-parse --verify main 2>$null | Out-Null
if ($? -eq $false) {
    Write-Host "🔄 Creating main branch..." -ForegroundColor Cyan
    git branch -M main
    Write-Host "✅ Main branch created" -ForegroundColor Green
    Write-Host ""
}

# Push to GitHub
Write-Host "🚀 Pushing to GitHub..." -ForegroundColor Cyan
git push -u origin main
if ($? -eq $false) {
    Write-Host ""
    Write-Host "❌ Push failed! Common issues:" -ForegroundColor Red
    Write-Host "   1. Check your repository URL" -ForegroundColor Yellow
    Write-Host "   2. Verify your credentials" -ForegroundColor Yellow
    Write-Host "   3. Make sure your GitHub token/SSH key is set up" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "For help, see: GITHUB_DEPLOYMENT.md" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "╔════════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║              ✅ Deployment Successful! ✅                      ║" -ForegroundColor Green
Write-Host "╚════════════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""
Write-Host "📍 Repository: $remoteUrl" -ForegroundColor Green
Write-Host "🌐 View online: $($remoteUrl -replace '\.git$', '')/tree/main" -ForegroundColor Green
Write-Host ""
Write-Host "📚 Next steps:" -ForegroundColor Cyan
Write-Host "   1. Visit your repository on GitHub" -ForegroundColor Yellow
Write-Host "   2. Update the README with your details" -ForegroundColor Yellow
Write-Host "   3. Enable GitHub Pages for documentation (optional)" -ForegroundColor Yellow
Write-Host "   4. Set up GitHub Actions for CI/CD (optional)" -ForegroundColor Yellow
Write-Host ""
Read-Host "Press Enter to exit"
