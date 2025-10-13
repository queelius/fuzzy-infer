# Documentation Deployment Guide

The fuzzy-infer documentation is deployed to both **GitHub Pages** and **ReadTheDocs** for maximum accessibility.

## 🌐 Live Documentation URLs

### GitHub Pages (Primary)
**URL**: https://queelius.github.io/fuzzy-infer/

- ✅ Automatically deployed via GitHub Actions
- ✅ Updates on every push to master branch
- ✅ Fast deployment (~2-3 minutes)

### ReadTheDocs (Secondary)
**URL**: https://fuzzy-infer.readthedocs.io/

- ✅ Automatically built on commit
- ✅ Version-specific documentation
- ✅ Search across versions

---

## 📋 Setup Instructions

### GitHub Pages Setup

1. **Enable GitHub Pages** (One-time setup):
   ```
   Repository → Settings → Pages
   Source: GitHub Actions
   ```

2. **Verify Workflow**:
   - Check `.github/workflows/docs.yml` exists
   - Workflow runs automatically on push to master
   - View progress: Repository → Actions tab

3. **Manual Trigger** (if needed):
   ```
   Repository → Actions → Deploy Documentation → Run workflow
   ```

### ReadTheDocs Setup

1. **Import Project** (One-time setup):
   - Go to https://readthedocs.org/
   - Sign in with GitHub
   - Click "Import a Project"
   - Select `fuzzy-infer` repository
   - Click "Next"

2. **Configure Build**:
   - Configuration file: `.readthedocs.yaml` (already created)
   - No additional settings needed
   - ReadTheDocs auto-detects MkDocs

3. **Build Triggers**:
   - Automatically builds on every push to master
   - Supports multiple versions (tags)
   - Manual build: Project → Builds → "Build Version"

---

## 🚀 Deployment Workflow

### Automatic Deployment (Recommended)

Every push to master triggers both deployments:

```bash
# Make changes to documentation
vim docs/guide/concepts.md

# Commit and push
git add .
git commit -m "Update documentation"
git push origin master

# Both platforms deploy automatically:
# - GitHub Actions builds and deploys to GitHub Pages
# - ReadTheDocs webhook triggers build
```

### Manual Local Testing

Before pushing, test documentation locally:

```bash
# Install dependencies
pip install mkdocs-material mkdocstrings[python] mkdocs-jupyter mkdocs-git-revision-date-localized-plugin

# Serve locally
mkdocs serve
# Open http://localhost:8000

# Build static site
mkdocs build
# Output in site/ directory
```

---

## 📊 Deployment Status

### Check GitHub Pages Deployment

1. Go to: https://github.com/queelius/fuzzy-infer/actions
2. Look for "Deploy Documentation" workflow
3. Green check = successful deployment
4. Red X = failed (click for details)

### Check ReadTheDocs Build

1. Go to: https://readthedocs.org/projects/fuzzy-infer/builds/
2. Check latest build status
3. Click build for detailed logs
4. Green = success, Red = failure

---

## 🔧 Troubleshooting

### GitHub Pages Issues

**Problem**: Workflow fails with permissions error
**Solution**:
```
Repository → Settings → Actions → General
Workflow permissions → "Read and write permissions"
```

**Problem**: 404 errors on deployed site
**Solution**:
```bash
# Ensure site/ directory is built
mkdocs build --strict

# Check mkdocs.yml site_url matches GitHub Pages URL
site_url: https://queelius.github.io/fuzzy-infer/
```

### ReadTheDocs Issues

**Problem**: Build fails with "Module not found"
**Solution**:
```bash
# Check docs/requirements.txt has all dependencies
# Add any missing packages
echo "missing-package>=1.0.0" >> docs/requirements.txt
```

**Problem**: Build timeout
**Solution**:
- Reduce notebook execution (set `execute: false` in mkdocs.yml)
- Simplify heavy documentation pages
- Contact ReadTheDocs support for timeout increase

---

## 🎯 Best Practices

### Documentation Updates

1. **Test locally first**: Always run `mkdocs serve` before committing
2. **Keep builds fast**: Minimize heavy computations in notebooks
3. **Use relative links**: Ensure links work in both deployments
4. **Check both sites**: Verify on both GitHub Pages and ReadTheDocs after push

### Version Management

```bash
# Create a new version/release
git tag -a v2.0.0 -m "Release v2.0.0"
git push origin v2.0.0

# ReadTheDocs automatically creates version
# Access at: https://fuzzy-infer.readthedocs.io/en/v2.0.0/
```

### Continuous Integration

The documentation is part of CI/CD:
- ✅ Builds tested on every pull request
- ✅ Deploys on merge to master
- ✅ Link checking (coming soon)
- ✅ Spell checking (coming soon)

---

## 📁 Key Files

| File | Purpose |
|------|---------|
| `.github/workflows/docs.yml` | GitHub Actions deployment |
| `.readthedocs.yaml` | ReadTheDocs configuration |
| `mkdocs.yml` | MkDocs configuration |
| `docs/requirements.txt` | Python dependencies for docs |
| `docs/` | All documentation source files |

---

## ✅ Verification Checklist

After making documentation changes:

- [ ] Local build succeeds: `mkdocs build --strict`
- [ ] Local preview works: `mkdocs serve`
- [ ] Changes committed and pushed
- [ ] GitHub Actions workflow passes
- [ ] GitHub Pages site updated (wait ~2-3 min)
- [ ] ReadTheDocs build succeeds
- [ ] ReadTheDocs site updated (wait ~5 min)
- [ ] Both sites accessible and correct

---

## 🎉 Success!

Your documentation is now deployed to both:
- https://queelius.github.io/fuzzy-infer/
- https://fuzzy-infer.readthedocs.io/

Users can find the documentation regardless of which platform they prefer!