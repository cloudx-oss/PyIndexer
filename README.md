<div align="center">
      <img src="./logo.webp" width="40%">
</div>

<h1 align="center">PyIndexer</h1>

<p align="center">
Private PyPI packages index hosted on GitHub Pages
</p>

---

<p align="center">
  <a href="#description">Description</a> •
  <a href="#setup">Setup</a> •
  <a href="#usage">Usage</a> •
  <a href="#github-actions-integration">GitHub Actions</a> •
  <a href="#references">References</a>
</p>

---

## Description

PyIndexer is a GitHub Pages-based PyPI index server that conforms to [PEP 503](https://www.python.org/dev/peps/pep-0503/). It allows you to:

- Host private Python packages on GitHub Pages
- Install packages via `pip` using a simple index URL
- Automatically register/update packages using GitHub Actions
- Manage your package index through GitHub workflows

**Key Features:**
- ✅ PEP 503 compliant
- ✅ Works with standard `pip` commands
- ✅ Automatic package registration via GitHub Actions
- ✅ Supports multiple package versions
- ✅ Free hosting on GitHub Pages

---

## Setup

### 1. Fork or Use This Repository

1. Fork this repository or use it as a template
2. Enable GitHub Pages in your repository settings:
   - Go to **Settings** → **Pages**
   - Set **Source** to `main` branch (or your default branch)
   - Set **Folder** to `/ (root)`
   - Save

### 2. Configure GitHub Pages

The repository will automatically serve the `index.html` and `packages/` directory via GitHub Pages at:
```
https://<your-username>.github.io/<repository-name>/packages/
```

### 3. Configure Repository Permissions

Since PyIndexer is open source, no authentication tokens are needed. The workflow will use the default `GITHUB_TOKEN` provided by GitHub Actions, which has read/write access to public repositories.

---

## Usage

### Installing Packages

Once packages are registered in your index, users can install them using `pip`:

```bash
# Install a package
python -m pip install <package-name> --extra-index-url https://<your-username>.github.io/<repository-name>/packages/

# Upgrade a package
python -m pip install <package-name> --upgrade --extra-index-url https://<your-username>.github.io/<repository-name>/packages/

# Install a specific version
python -m pip install <package-name>==1.0.0 --extra-index-url https://<your-username>.github.io/<repository-name>/packages/
```

**Example:**
```bash
python -m pip install my-package --extra-index-url https://cloudx-oss.github.io/PyIndexer/packages/
```

### Using in requirements.txt

```txt
--extra-index-url https://<your-username>.github.io/<repository-name>/packages/
my-package==1.0.0
another-package>=2.0.0
```

---

## GitHub Actions Integration

### Overview

PyIndexer can be integrated into your package repositories using GitHub Actions. When you publish a new release or tag, the workflow automatically registers your package in the PyIndexer index.

### How It Works

1. **Your Package Repository** → Publishes a release/tag
2. **GitHub Actions Workflow** → Extracts package metadata
3. **PyIndexer Repository** → Registers/updates the package
4. **GitHub Pages** → Serves the updated index
5. **Users** → Install packages via `pip`

### Setting Up GitHub Actions in Your Package Repository

**Quick Start:** Copy the example workflow file `.github/workflows/register-package-example.yml` from this repository to your package repository's `.github/workflows/` directory, then customize it.

**Important:** This workflow file is an **example** - you need to copy it to **your package repository**, not use it in the PyIndexer repository itself.

Here's the workflow structure:

```yaml
name: Register Package in PyIndexer

on:
  release:
    types: [published]
  workflow_dispatch:
    inputs:
      version:
        description: 'Package version'
        required: true
        type: string

permissions:
  contents: read

jobs:
  metadata:
    runs-on: ubuntu-latest
    outputs:
      name: ${{ steps.meta.outputs.name }}
      version: ${{ steps.meta.outputs.version }}
      description: ${{ steps.meta.outputs.description }}
      homepage: ${{ steps.meta.outputs.homepage }}
      owner: ${{ steps.meta.outputs.owner }}
    steps:
      - name: Extract metadata
        id: meta
        run: |
          # Extract package name from setup.py, pyproject.toml, or environment
          PACKAGE_NAME=$(python -c "import setuptools; print(setuptools.find_packages()[0] if setuptools.find_packages() else 'your-package-name')" || echo "your-package-name")
          VERSION="${{ github.event.release.tag_name || inputs.version }}"
          DESCRIPTION="${{ github.event.release.body || 'Package description' }}"
          HOMEPAGE="${{ github.event.repository.html_url }}"
          OWNER="${{ github.repository_owner }}"
          
          echo "name=$PACKAGE_NAME" >> $GITHUB_OUTPUT
          echo "version=$VERSION" >> $GITHUB_OUTPUT
          echo "description=$DESCRIPTION" >> $GITHUB_OUTPUT
          echo "homepage=$HOMEPAGE" >> $GITHUB_OUTPUT
          echo "owner=$OWNER" >> $GITHUB_OUTPUT

  register:
    needs: [metadata]
    runs-on: ubuntu-latest
    
    steps:
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      
      - name: Checkout PyIndexer repository
        uses: actions/checkout@v4
        with:
          # IMPORTANT: Replace with your PyIndexer repository name
          # Example: cloudx-oss/PyIndexer
          repository: <your-username>/<pyindexer-repo-name>
          ref: main
          path: .
      
      - name: Register Package
        env:
          PKG_ACTION: REGISTER
          PKG_NAME: ${{ needs.metadata.outputs.name }}
          PKG_VERSION: ${{ needs.metadata.outputs.version }}
          PKG_AUTHOR: ${{ needs.metadata.outputs.owner }}
          PKG_SHORT_DESC: ${{ needs.metadata.outputs.description }}
          PKG_HOMEPAGE: ${{ needs.metadata.outputs.homepage }}
        run: |
          echo "Registering package: $PKG_NAME version $PKG_VERSION"
          echo "Author: $PKG_AUTHOR"
          echo "Description: $PKG_SHORT_DESC"
          echo "Homepage: $PKG_HOMEPAGE"
          pip install beautifulsoup4
          python .github/actions.py
      
      - name: Commit and push PyIndexer repository
        env:
          PKG_NAME: ${{ needs.metadata.outputs.name }}
          PKG_VERSION: ${{ needs.metadata.outputs.version }}
        run: |
          export COMMIT_MESSAGE="Register $PKG_NAME::$PKG_VERSION in PyPI index"
          git config user.name "GitHub Actions Bot"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git add .
          git commit -m "$COMMIT_MESSAGE" || exit 0
          git push
```


### Workflow Explanation

1. **Metadata Job** (`metadata`):
   - Extracts package information from your repository
   - Gets package name, version, description, homepage, and owner
   - Outputs metadata for the register job

2. **Register Job** (`register`):
   - **Needs**: `metadata` job (waits for metadata extraction)
   - Checks out the PyIndexer repository (uses default GITHUB_TOKEN for public repos)
   - Sets environment variables with package metadata
   - Runs `.github/actions.py` which calls `register()` function
   - Commits changes to `index.html` and creates `packages/<name>/index.html`
   - Pushes changes to trigger GitHub Pages update

3. **GitHub Pages**: Automatically rebuilds and serves the updated index

### Important Notes

- **Copy the workflow to your package repository** - Don't use it in the PyIndexer repo itself
- The workflow uses `needs: [metadata]` to ensure metadata is extracted first
- The PyIndexer repository is checked out with write permissions (using default GITHUB_TOKEN)
- If a package already exists, it will be updated (new version added) instead of creating a duplicate
- The commit message includes package name and version for easy tracking
- **No secrets/tokens needed** for open source repositories

### Step-by-Step Setup

1. **Copy the example workflow:**
   ```bash
   # From your package repository
   curl -o .github/workflows/register-package.yml \
     https://raw.githubusercontent.com/<your-username>/PyIndexer/main/.github/workflows/register-package-example.yml
   ```

2. **Edit the workflow file:**
   - Replace `<your-username>/<pyindexer-repo-name>` with your actual PyIndexer repository
   - Customize the metadata extraction logic for your package structure
   - Adjust package name extraction if needed

3. **Commit and push:**
   ```bash
   git add .github/workflows/register-package.yml
   git commit -m "Add PyIndexer registration workflow"
   git push
   ```

4. **Test it:**
   - Create a new release in your package repository
   - The workflow will automatically register your package in PyIndexer
   - Or use "Run workflow" → "workflow_dispatch" to test manually

**Note:** The example workflow file (`.github/workflows/register-package-example.yml`) is for reference only - copy it to your package repository, don't use it in PyIndexer itself.

### Manual Registration

You can also manually trigger registration using `workflow_dispatch`:

```yaml
on:
  workflow_dispatch:
    inputs:
      package_name:
        description: 'Package name'
        required: true
        type: string
      version:
        description: 'Package version'
        required: true
        type: string
      description:
        description: 'Package description'
        required: true
        type: string
      homepage:
        description: 'Package homepage URL'
        required: true
        type: string
```

### Updating Packages

When you register a package that already exists, PyIndexer automatically updates it by adding a new version entry. The workflow handles this automatically.

### Deleting Packages

To delete a package, use the manual workflow in the PyIndexer repository:

1. Go to **Actions** → **Delete Package**
2. Click **Run workflow**
3. Enter the package name
4. The package will be removed from the index

---

## Local Development

### Testing Locally

```bash
# Install dependencies
pip install -r requirements-dev.txt

# Run tests
make test
# or
pytest tests/

# Test with local server
python tests/integration/pip_server_helper.py
```

### Manual Package Registration

```python
from src.register import register

register(
    pkg_name='my-package',
    version='1.0.0',
    author='Your Name',
    short_desc='Package description',
    homepage='https://github.com/username/repo'
)
```

### Manual Package Update

```python
from src.update import update

update(
    pkg_name='my-package',
    version='1.1.0',
    homepage='https://github.com/username/repo'
)
```

### Manual Package Deletion

```python
from src.delete import delete

delete(pkg_name='my-package')
```

---

## Project Structure

```
PyIndexer/
├── .github/
│   ├── actions.py          # GitHub Actions entry point
│   └── workflows/
│       └── delete.yaml      # Delete package workflow
├── packages/               # Generated package pages
│   └── <package-name>/
│       └── index.html      # Package version page
├── src/
│   ├── cfg.py              # Configuration and templates
│   ├── register.py         # Register new packages
│   ├── update.py           # Update existing packages
│   ├── delete.py           # Delete packages
│   └── utils.py            # Utility functions
├── static/                 # CSS and JavaScript files
├── index.html              # Main package index
├── requirements.txt        # Runtime dependencies
└── requirements-dev.txt    # Development dependencies
```

---

## How It Works

1. **Package Registration**: When a package is registered:
   - A new entry is added to `index.html`
   - A package page is created in `packages/<package-name>/index.html`
   - The package page contains git+ URLs pointing to the package repository

2. **Package Installation**: When users run `pip install`:
   - Pip queries the index at `https://<username>.github.io/<repo>/packages/`
   - Pip finds the package page with version links
   - Pip installs directly from the git repository using the git+ URL

3. **Version Management**: 
   - Each version is listed on the package page
   - Stable versions update the main index
   - Prerelease versions are listed separately

---

## Testing

The project includes comprehensive tests:

- **Unit Tests**: Test individual functions with mocking
- **Integration Tests**: Test file/folder creation and pip compatibility
- **GitHub Actions Tests**: Test the actions.py wrapper

Run all tests:
```bash
make test
# or
pytest tests/ -v
```

---

## Troubleshooting

### Package Not Found

- Verify the package is registered in the index
- Check the package name matches exactly (case-sensitive)
- Ensure GitHub Pages is enabled and deployed

### GitHub Actions Fails

- Ensure the PyIndexer repository name/path is correct in the workflow
- Verify the PyIndexer repository is public (or set up PAT if private)
- Check that the workflow file is in `.github/workflows/` directory
- Verify package metadata extraction is working correctly

### Installation Fails

- Verify the git repository URL is accessible
- Check the package repository has the specified version/tag
- Ensure GitHub authentication is configured for private repos

---

## Useful links & Credits ✨

- [PEP 503 - Simple Repository API](https://www.python.org/dev/peps/pep-0503/)
- [GitHub Pages Documentation](https://docs.github.com/en/pages)
- [github-hosted-pypi](https://github.com/astariul/github-hosted-pypi) - Original inspiration

---

## License

See [LICENSE.md](LICENSE.md) for details.
