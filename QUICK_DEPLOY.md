# 📤 Deploy to GitHub - Quick Start Guide

## ⚡ 30-Second Deployment

### Option 1: Automatic Script (Easiest)

**Step 1:** Double-click `deploy_github.bat` in your project folder

**Step 2:** Answer prompts:
- Enter your GitHub repository URL (from https://github.com/new)
- Enter commit message (just press Enter for default)

**Step 3:** Done! Your code is on GitHub 🎉

---

### Option 2: PowerShell Script

Open PowerShell in the project directory and run:
```powershell
powershell -ExecutionPolicy Bypass -File deploy_github.ps1
```

---

### Option 3: Manual Commands (Step-by-step)

```powershell
# 1. Create repository on GitHub first at: https://github.com/new

# 2. Copy your repo URL and run these commands:

git init
git add .
git commit -m "Initial commit: Crop Leaf DCGAN - Production Ready"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/crop-leaf-dcgan.git
git push -u origin main
```

---

## 🎯 Before You Start

1. **Create GitHub Account** (if you don't have one)
   - Go to https://github.com/signup
   - Verify your email

2. **Create Empty Repository**
   - Go to https://github.com/new
   - Repository name: `crop-leaf-dcgan`
   - Keep it **empty** (no README, .gitignore, or license)
   - Click "Create repository"

3. **Copy Repository URL**
   - Copy the HTTPS URL from your new repository
   - Example: `https://github.com/YOUR_USERNAME/crop-leaf-dcgan.git`

---

## ✅ Verification Checklist

After deployment:

- [ ] Visit `https://github.com/YOUR_USERNAME/crop-leaf-dcgan`
- [ ] See all your code files (src/, examples/, configs/, etc.)
- [ ] See your documentation files (README.md, docs/, etc.)
- [ ] See the .gitignore and requirements.txt
- [ ] Green "Code" button shows "main" branch

---

## 📊 What Gets Uploaded

✅ **Will be uploaded:**
- All Python source code
- All configuration files (YAML)
- All documentation (MD files)
- Examples and notebooks
- README and guides

❌ **Won't be uploaded** (already configured in .gitignore):
- Large model checkpoints (`.keras`, `.h5` files)
- Virtual environment (`venv/`)
- Generated cache files
- IDE settings

---

## 🔐 Authentication Help

### If you get "Permission denied" or "Authentication failed":

**Option A: Use GitHub Token (Recommended)**
1. Go to https://github.com/settings/tokens
2. Click "Generate new token (classic)"
3. Select: `repo`, `read:user`, `user:email`
4. Copy the token
5. When prompted for password, **paste the token**

**Option B: Use SSH Key**
1. Generate key: `ssh-keygen -t ed25519 -C "your_email@example.com"`
2. Add to GitHub: https://github.com/settings/ssh/new
3. Use SSH URL: `git@github.com:YOUR_USERNAME/crop-leaf-dcgan.git`

---

## 📝 After Deployment

### Update your README on GitHub
1. Go to your repository
2. Click "README.md"
3. Click the pencil icon to edit
4. Add your details and save

### Share your project
- Copy your repo URL: `https://github.com/YOUR_USERNAME/crop-leaf-dcgan`
- Share on LinkedIn, Twitter, etc.

### Enable GitHub Pages (Optional)
1. Go to Settings → Pages
2. Source: main branch, /root
3. Your docs will be at: `https://YOUR_USERNAME.github.io/crop-leaf-dcgan/`

---

## 🆘 Troubleshooting

| Problem | Solution |
|---------|----------|
| "fatal: not a git repository" | Run `git init` first |
| "fatal: remote origin already exists" | Run `git remote remove origin` then `git remote add origin [URL]` |
| "Permission denied (publickey)" | Set up SSH keys or use GitHub token |
| "fatal: branch 'main' already exists" | Run `git branch -D main` then `git branch -M main` |
| "Large file" errors | Files are already in .gitignore |

---

## 🎓 Learn More

- GitHub Guides: https://guides.github.com
- Git Documentation: https://git-scm.com/doc
- Your deployment guide: See `GITHUB_DEPLOYMENT.md`

---

## 🚀 Success!

Once your code is on GitHub:
- ✅ Project is backed up in the cloud
- ✅ Easy to share with collaborators
- ✅ Version history is tracked
- ✅ Can set up CI/CD workflows
- ✅ Can host documentation

**Your repository is ready to go!** 🎉

---

**Created:** January 31, 2026
**Project:** Crop Leaf DCGAN v1.0.0
