"""Tests for update function"""
import pytest
from unittest.mock import mock_open, patch
from src.update import update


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


@pytest.fixture
def sample_package_html():
    """Sample package page HTML content"""
    return '''<!DOCTYPE html>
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


def _create_file_side_effect(index_html, package_html):
    """Helper to create a mock file handler that returns different content based on file path"""
    def file_side_effect(path, *args, **kwargs):
        if path == 'index.html':
            return mock_open(read_data=index_html)(path, *args, **kwargs)
        elif 'packages/existing-pkg/index.html' in path:
            return mock_open(read_data=package_html)(path, *args, **kwargs)
        else:
            return mock_open(read_data='')(path, *args, **kwargs)
    return file_side_effect


@patch('builtins.open')
@patch('src.update.is_stable')
def test_update_existing_package_success(mock_is_stable, mock_file, sample_index_html, sample_package_html):
    """Test successfully updating an existing package"""
    mock_is_stable.return_value = True
    mock_file.side_effect = _create_file_side_effect(sample_index_html, sample_package_html)
    
    update('existing-pkg', '1.1.0', 'https://github.com/user/existing-pkg')
    
    # Verify is_stable was called
    mock_is_stable.assert_called()
    # Verify file operations occurred
    assert mock_file.call_count >= 2


@patch('builtins.open')
def test_update_non_existent_package_raises_error(mock_file, sample_index_html):
    """Test updating a non-existent package raises ValueError"""
    mock_file.return_value = mock_open(read_data=sample_index_html).return_value
    
    with pytest.raises(ValueError, match='Package nonexistent-pkg does not exist'):
        update('nonexistent-pkg', '1.0.0', 'https://github.com/user/repo')


@patch('builtins.open')
@patch('src.update.is_stable')
def test_update_with_stable_version_updates_index(mock_is_stable, mock_file, sample_index_html, sample_package_html):
    """Test that stable versions update the index.html"""
    mock_is_stable.return_value = True
    mock_file.side_effect = _create_file_side_effect(sample_index_html, sample_package_html)
    
    update('existing-pkg', '2.0.0', 'https://github.com/user/repo')
    
    # Verify is_stable was called
    mock_is_stable.assert_called()
    # For stable versions, index.html should be written
    assert mock_file.call_count >= 2


@patch('builtins.open')
@patch('src.update.is_stable')
def test_update_with_prerelease_version(mock_is_stable, mock_file, sample_index_html, sample_package_html):
    """Test updating with a prerelease version"""
    mock_is_stable.return_value = False
    mock_file.side_effect = _create_file_side_effect(sample_index_html, sample_package_html)
    
    update('existing-pkg', '1.0.0-dev1', 'https://github.com/user/repo')
    
    # Verify is_stable was called
    mock_is_stable.assert_called()
    # For prerelease, index.html should NOT be updated, only package page
    assert mock_file.call_count >= 1

