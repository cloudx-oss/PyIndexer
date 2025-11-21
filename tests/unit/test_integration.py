"""Integration tests that combine multiple operations"""
import pytest
from unittest.mock import mock_open, patch, MagicMock
from src.register import register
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
@patch('os.makedirs')
@patch('src.register.update')
def test_register_then_update_flow(mock_update, mock_makedirs, mock_file, sample_index_html):
    """Test the flow where register detects existing package and calls update"""
    mock_file.return_value = mock_open(read_data=sample_index_html).return_value
    mock_file.return_value.write = MagicMock()
    
    # First attempt to register existing package
    register(
        pkg_name='existing-pkg',
        version='1.1.0',
        author='Author',
        short_desc='Description',
        homepage='https://github.com/user/repo'
    )
    
    # Should call update instead of creating new package
    mock_update.assert_called_once()
    mock_makedirs.assert_not_called()


@patch('builtins.open', new_callable=mock_open, read_data='''<!DOCTYPE html>
<html>
<body>
<div class="card-container">
</div>
</body>
</html>''')
@patch('os.path.exists')
def test_delete_empty_index(mock_exists, mock_file):
    """Test deleting from an empty index"""
    mock_exists.return_value = False
    
    with pytest.raises(ValueError):
        delete('any-package')

