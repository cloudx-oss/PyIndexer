# Integration Tests for Pip Install and Upgrade

This directory contains integration tests for testing pip install and upgrade functionality with PyIndexer.

## Test Files

### `test_pip_install.py`
Automated tests that verify:
- Index structure is correct for pip
- Package pages contain proper git links (PEP 503 compliance)
- Multiple versions are created for upgrade scenarios
- Pip can discover packages from the index

### `test_pip_manual.py`
Manual test script for interactive testing (requires manual intervention).
**Note:** This test is skipped by default. To run it, use:
```bash
RUN_MANUAL_TESTS=1 pytest tests/integration/test_pip_manual.py -s
```
However, it's recommended to use the helper script instead (see below).

## Running Tests

### Run all integration tests:
```bash
pytest tests/integration/test_pip_install.py -v
```

### Run specific test:
```bash
pytest tests/integration/test_pip_install.py::test_pip_index_structure -v
```

## Manual Testing with Local Server

For manual testing of actual pip install/upgrade commands, use the helper script:

```bash
python tests/integration/pip_server_helper.py
# Or from project root:
python -m tests.integration.pip_server_helper
```

This will:
1. Start a local HTTP server on port 8000
2. Register a test package
3. Provide you with pip commands to test

Then in another terminal, you can test:

```bash
# Install a package
python -m pip install <package-name> --extra-index-url http://localhost:8000/packages/

# Upgrade a package
python -m pip install <package-name> --upgrade --extra-index-url http://localhost:8000/packages/
```

## Testing with Real GitHub Packages

To test with real packages:

1. Register a package pointing to a real GitHub repository:
```python
from src.register import register

register(
    pkg_name='your-package',
    version='1.0.0',
    author='Your Name',
    short_desc='Your package description',
    homepage='https://github.com/your-username/your-repo'
)
```

2. Start a local server (or deploy to GitHub Pages)

3. Test pip install:
```bash
python -m pip install your-package --extra-index-url http://localhost:8000/packages/
```

4. Update the package version:
```python
from src.update import update

update(
    pkg_name='your-package',
    version='1.1.0',
    homepage='https://github.com/your-username/your-repo'
)
```

5. Test pip upgrade:
```bash
python -m pip install your-package --upgrade --extra-index-url http://localhost:8000/packages/
```

## Notes

- These tests use temporary directories and don't modify your actual project files
- The HTTP server tests require an available port (default: 8000)
- Some tests may be skipped if network access or git repositories are unavailable
- The tests verify PEP 503 compliance for PyPI index structure

