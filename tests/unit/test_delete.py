"""Tests for delete function"""
import pytest
from unittest.mock import mock_open, patch, MagicMock
from src.delete import delete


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
@patch('os.path.exists')
@patch('shutil.rmtree')
def test_delete_existing_package_success(mock_rmtree, mock_exists, mock_file, sample_index_html):
    """Test successfully deleting an existing package"""
    mock_file.return_value = mock_open(read_data=sample_index_html).return_value
    mock_exists.return_value = True
    mock_file.return_value.write = MagicMock()
    
    delete('existing-pkg')
    
    # Verify directory removal was attempted
    mock_rmtree.assert_called_once_with('packages/existing-pkg')
    
    # Verify file was written (index.html updated)
    assert mock_file.return_value.write.called


@patch('builtins.open')
@patch('os.path.exists')
def test_delete_non_existent_package_raises_error(mock_exists, mock_file, sample_index_html):
    """Test deleting a non-existent package raises ValueError"""
    mock_file.return_value = mock_open(read_data=sample_index_html).return_value
    mock_exists.return_value = False
    
    with pytest.raises(ValueError, match='Package nonexistent-pkg does not exist'):
        delete('nonexistent-pkg')


@patch('builtins.open')
@patch('os.path.exists')
@patch('shutil.rmtree')
def test_delete_normalizes_package_name(mock_rmtree, mock_exists, mock_file):
    """Test that package name is normalized before deletion"""
    mock_exists.return_value = True
    
    # Create HTML with package that has underscores/dots in href but normalized name
    html_with_normalized = '''<!DOCTYPE html>
<html>
<body>
<div class="card-container">
    <a class="card" href="packages/test-package-name/index.html">
        <span class="package-name">test-package-name</span>
        <span class="version">1.0.0</span>
        <span class="description">Test package</span>
    </a>
</div>
</body>
</html>'''
    
    mock_file.return_value = mock_open(read_data=html_with_normalized).return_value
    mock_file.return_value.write = MagicMock()
    
    # Delete using a name with underscores/dots
    delete('Test_Package.Name')
    
    # Verify directory removal uses normalized name
    mock_rmtree.assert_called_once_with('packages/test-package-name')


@patch('builtins.open', new_callable=mock_open, read_data='''<!DOCTYPE html>
<html>
<body>
<div class="card-container">
</div>
</body>
</html>''')
@patch('os.path.exists')
def test_delete_package_not_in_index_raises_error(mock_exists, mock_file):
    """Test deleting a package that's not in the index raises error"""
    mock_exists.return_value = False
    
    with pytest.raises(ValueError, match='Package test-pkg does not exist'):
        delete('test-pkg')

