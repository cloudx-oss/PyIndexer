"""Tests for utility functions"""
from bs4 import BeautifulSoup
from src.utils import normalize, normalize_version, package_exists, is_stable, transform_github_url


SAMPLE_INDEX_HTML = '''<!DOCTYPE html>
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


def test_normalize():
    """Test package name normalization"""
    assert normalize('Test_Package.Name') == 'test-package-name'
    assert normalize('test-package') == 'test-package'
    assert normalize('test.package') == 'test-package'
    assert normalize('test__package') == 'test-package'


def test_normalize_version():
    """Test version normalization"""
    assert normalize_version('v1.0.0') == '1.0.0'
    assert normalize_version('V2.0.0') == '2.0.0'
    assert normalize_version('1.0.0') == '1.0.0'
    assert normalize_version('1.0.0-dev') == '1.0.0-dev'


def test_is_stable():
    """Test version stability check"""
    assert is_stable('1.0.0') is True
    assert is_stable('2.3.4') is True
    assert is_stable('1.0.0-dev') is False
    assert is_stable('1.0.0a1') is False
    assert is_stable('1.0.0b2') is False
    assert is_stable('1.0.0rc1') is False


def test_package_exists():
    """Test package existence check"""
    soup = BeautifulSoup(SAMPLE_INDEX_HTML, 'html.parser')
    assert package_exists(soup, 'existing-pkg') is True
    assert package_exists(soup, 'nonexistent-pkg') is False


def test_transform_github_url():
    """Test GitHub URL transformation"""
    url = 'https://github.com/user/repo'
    result = transform_github_url(url)
    assert result == 'https://github.com/user/repo/blob/main/README.md'
    
    url_with_slash = 'https://github.com/user/repo/'
    result = transform_github_url(url_with_slash)
    assert result == 'https://github.com/user/repo/blob/main/README.md'

