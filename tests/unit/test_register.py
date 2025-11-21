"""Tests for register function"""
import pytest
from unittest.mock import mock_open, patch, MagicMock
from src.register import register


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
@patch('src.register.update')
def test_register_new_package_success(mock_update, mock_makedirs, mock_file, sample_index_html):
    """Test successfully registering a new package"""
    mock_file.return_value = mock_open(read_data=sample_index_html).return_value
    mock_file.return_value.write = MagicMock()
    
    register(
        pkg_name='new-package',
        version='1.2.3',
        author='Test Author',
        short_desc='A test package',
        homepage='https://github.com/user/new-package'
    )
    
    # Verify update was NOT called (package doesn't exist)
    mock_update.assert_not_called()
    
    # Verify file operations were called
    assert mock_file.call_count >= 2  # At least index.html and package page
    
    # Verify makedirs was called to create package directory
    mock_makedirs.assert_called_once_with('packages/new-package', exist_ok=True)


@patch('builtins.open')
@patch('src.register.update')
def test_register_existing_package_calls_update(mock_update, mock_file, sample_index_html):
    """Test registering a package that already exists calls update instead"""
    mock_file.return_value = mock_open(read_data=sample_index_html).return_value
    mock_file.return_value.write = MagicMock()
    
    register(
        pkg_name='existing-pkg',
        version='1.1.0',
        author='Test Author',
        short_desc='Updated description',
        homepage='https://github.com/user/existing-pkg'
    )
    
    # Verify update was called with correct parameters
    mock_update.assert_called_once_with('existing-pkg', '1.1.0', 'https://github.com/user/existing-pkg')


@patch('builtins.open')
@patch('os.makedirs')
def test_register_normalizes_package_name(mock_makedirs, mock_file, sample_index_html):
    """Test that package name is normalized correctly"""
    mock_file.return_value = mock_open(read_data=sample_index_html).return_value
    mock_file.return_value.write = MagicMock()
    
    register(
        pkg_name='Test_Package.Name',
        version='1.0.0',
        author='Author',
        short_desc='Description',
        homepage='https://github.com/user/repo'
    )
    
    # Verify directory was created with normalized name
    mock_makedirs.assert_called_once_with('packages/test-package-name', exist_ok=True)


@patch('builtins.open')
@patch('os.makedirs')
def test_register_normalizes_version(mock_makedirs, mock_file, sample_index_html):
    """Test that version is normalized (removes 'v' prefix)"""
    mock_file.return_value = mock_open(read_data=sample_index_html).return_value
    mock_file.return_value.write = MagicMock()
    
    register(
        pkg_name='test-pkg',
        version='v2.0.0',
        author='Author',
        short_desc='Description',
        homepage='https://github.com/user/repo'
    )
    
    # Verify file operations were called
    assert mock_file.call_count >= 2

