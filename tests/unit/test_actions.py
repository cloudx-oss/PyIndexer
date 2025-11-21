"""Tests for GitHub Actions wrapper (actions.py)"""
import os
import sys
import pytest
import importlib.util
from unittest.mock import patch, MagicMock, mock_open
from pathlib import Path

# Import actions.py directly since .github starts with a dot
project_root = Path(__file__).parent.parent.parent
actions_path = project_root / '.github' / 'actions.py'
spec = importlib.util.spec_from_file_location("github_actions", actions_path)
actions_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(actions_module)
main = actions_module.main
register_func = actions_module.register
delete_func = actions_module.delete


@pytest.fixture
def sample_index_html():
    """Sample index.html content"""
    return '''<!DOCTYPE html>
<html>
<body>
<div class="card-container">
    <a class="card" href="packages/existing-pkg/index.html">
        <span class="package-name">existing-pkg</span>
        <span class="version">1.0.0</span>
        <span class="description">Existing package</span>
    </a>
</div>
</body>
</html>'''


@patch('builtins.open')
@patch('os.makedirs')
def test_actions_register_new_package(mock_makedirs, mock_file, sample_index_html, monkeypatch):
    """Test REGISTER action with environment variables"""
    mock_file.return_value = mock_open(read_data=sample_index_html).return_value
    mock_file.return_value.write = MagicMock()
    
    # Set environment variables
    monkeypatch.setenv('PKG_ACTION', 'REGISTER')
    monkeypatch.setenv('PKG_NAME', 'test-package')
    monkeypatch.setenv('PKG_VERSION', '1.0.0')
    monkeypatch.setenv('PKG_AUTHOR', 'Test Author')
    monkeypatch.setenv('PKG_SHORT_DESC', 'Test description')
    monkeypatch.setenv('PKG_HOMEPAGE', 'https://github.com/user/repo')
    
    # Patch register function in the actions module
    with patch.object(actions_module, 'register', wraps=register_func) as mock_register:
        main()
        
        # Verify register was called with correct parameters
        mock_register.assert_called_once_with(
            pkg_name='test-package',
            version='1.0.0',
            author='Test Author',
            short_desc='Test description',
            homepage='https://github.com/user/repo'
        )


@patch('builtins.open')
@patch('os.path.exists')
@patch('shutil.rmtree')
def test_actions_delete_package(mock_rmtree, mock_exists, mock_file, sample_index_html, monkeypatch):
    """Test DELETE action with environment variables"""
    mock_file.return_value = mock_open(read_data=sample_index_html).return_value
    mock_file.return_value.write = MagicMock()
    mock_exists.return_value = True
    
    # Set environment variables
    monkeypatch.setenv('PKG_ACTION', 'DELETE')
    monkeypatch.setenv('PKG_NAME', 'existing-pkg')  # Use existing package from sample
    
    # Patch delete function in the actions module
    with patch.object(actions_module, 'delete', wraps=delete_func) as mock_delete:
        main()
        
        # Verify delete was called with correct parameter
        mock_delete.assert_called_once_with(pkg_name='existing-pkg')


def test_actions_no_action(monkeypatch):
    """Test that nothing happens when PKG_ACTION is not set"""
    # Clear PKG_ACTION
    monkeypatch.delenv('PKG_ACTION', raising=False)
    
    # Patch both functions
    with patch.object(actions_module, 'register') as mock_register, \
         patch.object(actions_module, 'delete') as mock_delete:
        main()
        
        # Verify neither function was called
        mock_register.assert_not_called()
        mock_delete.assert_not_called()


def test_actions_invalid_action(monkeypatch):
    """Test that nothing happens when PKG_ACTION is invalid"""
    monkeypatch.setenv('PKG_ACTION', 'INVALID_ACTION')
    
    # Patch both functions
    with patch.object(actions_module, 'register') as mock_register, \
         patch.object(actions_module, 'delete') as mock_delete:
        main()
        
        # Verify neither function was called
        mock_register.assert_not_called()
        mock_delete.assert_not_called()


@patch('builtins.open')
@patch('os.makedirs')
def test_actions_register_missing_env_vars(mock_makedirs, mock_file, sample_index_html, monkeypatch):
    """Test REGISTER action fails gracefully when required env vars are missing"""
    mock_file.return_value = mock_open(read_data=sample_index_html).return_value
    mock_file.return_value.write = MagicMock()
    
    # Set only PKG_ACTION, missing other required vars
    monkeypatch.setenv('PKG_ACTION', 'REGISTER')
    monkeypatch.setenv('PKG_NAME', 'test-package')
    # Missing PKG_VERSION, PKG_AUTHOR, etc.
    
    # Should raise KeyError when trying to access missing env vars
    with pytest.raises(KeyError):
        main()


@patch('builtins.open')
@patch('src.update.is_stable')
def test_actions_register_existing_package_calls_update(mock_is_stable, mock_file, sample_index_html, monkeypatch):
    """Test REGISTER action calls register which handles existing packages"""
    mock_is_stable.return_value = True
    
    # Mock file operations for both index.html and package page
    def file_side_effect(path, *args, **kwargs):
        if path == 'index.html':
            return mock_open(read_data=sample_index_html)(path, *args, **kwargs)
        elif 'packages/existing-pkg/index.html' in path:
            package_html = '''<!DOCTYPE html>
<html>
<body>
<h1>existing-pkg</h1>
<span id="latest-main-version">1.0.0</span>
<section class="versions">
    <div class="version-entry" id="1.0.0">
        <a href="git+https://github.com/user/repo@1.0.0#egg=existing-pkg-1.0.0">1.0.0</a>
    </div>
</section>
</body>
</html>'''
            return mock_open(read_data=package_html)(path, *args, **kwargs)
        else:
            return mock_open(read_data='')(path, *args, **kwargs)
    
    mock_file.side_effect = file_side_effect
    
    # Set environment variables for existing package
    monkeypatch.setenv('PKG_ACTION', 'REGISTER')
    monkeypatch.setenv('PKG_NAME', 'existing-pkg')
    monkeypatch.setenv('PKG_VERSION', '1.1.0')
    monkeypatch.setenv('PKG_AUTHOR', 'Test Author')
    monkeypatch.setenv('PKG_SHORT_DESC', 'Updated description')
    monkeypatch.setenv('PKG_HOMEPAGE', 'https://github.com/user/existing-pkg')
    
    # Patch register function
    with patch.object(actions_module, 'register', wraps=register_func) as mock_register:
        main()
        
        # Verify register was called (it will internally call update for existing packages)
        mock_register.assert_called_once()

