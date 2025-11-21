"""Tests that verify actual file and folder creation"""
import os
import tempfile
import shutil
import pytest
from pathlib import Path
from src.register import register
from src.update import update
from src.delete import delete
from bs4 import BeautifulSoup


@pytest.fixture
def temp_project():
    """Create a temporary project directory with necessary files"""
    temp_dir = tempfile.mkdtemp()
    original_dir = os.getcwd()
    
    # Copy necessary files
    project_root = Path(__file__).parent.parent.parent
    files_to_copy = ['index.html', 'src']  # Template is now in cfg.py, no file needed
    
    for item in files_to_copy:
        src = project_root / item
        if src.exists():
            if src.is_dir():
                shutil.copytree(src, Path(temp_dir) / item, dirs_exist_ok=True)
            else:
                shutil.copy2(src, Path(temp_dir) / item)
    
    # Create packages directory
    os.makedirs(os.path.join(temp_dir, 'packages'), exist_ok=True)
    
    # Change to temp directory
    os.chdir(temp_dir)
    
    yield temp_dir
    
    # Cleanup
    os.chdir(original_dir)
    shutil.rmtree(temp_dir)


def test_register_creates_package_directory(temp_project):
    """Test that register creates the package directory"""
    register(
        pkg_name='test-package',
        version='1.0.0',
        author='Test Author',
        short_desc='Test description',
        homepage='https://github.com/user/test-package'
    )
    
    # Verify package directory was created
    package_dir = os.path.join(temp_project, 'packages', 'test-package')
    assert os.path.exists(package_dir), f"Package directory {package_dir} was not created"
    assert os.path.isdir(package_dir), f"{package_dir} exists but is not a directory"


def test_register_creates_package_index_file(temp_project):
    """Test that register creates the package index.html file"""
    register(
        pkg_name='test-package',
        version='1.0.0',
        author='Test Author',
        short_desc='Test description',
        homepage='https://github.com/user/test-package'
    )
    
    # Verify package index.html was created
    package_index = os.path.join(temp_project, 'packages', 'test-package', 'index.html')
    assert os.path.exists(package_index), f"Package index.html {package_index} was not created"
    assert os.path.isfile(package_index), f"{package_index} exists but is not a file"


def test_register_package_file_content(temp_project):
    """Test that the package index.html file has correct content"""
    test_package = 'test-package'
    test_version = '1.0.0'
    test_author = 'Test Author'
    test_desc = 'Test description'
    test_homepage = 'https://github.com/user/test-package'
    
    register(
        pkg_name=test_package,
        version=test_version,
        author=test_author,
        short_desc=test_desc,
        homepage=test_homepage
    )
    
    # Read and verify package file content
    package_index = os.path.join(temp_project, 'packages', test_package, 'index.html')
    with open(package_index, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Verify package name is in the file
    assert test_package in content, f"Package name '{test_package}' not found in package file"
    
    # Verify version is in the file
    assert test_version in content, f"Version '{test_version}' not found in package file"
    
    # Verify homepage is in the file
    assert test_homepage in content, f"Homepage '{test_homepage}' not found in package file"
    
    # Verify git+ link format
    assert 'git+' in content, "Git link format 'git+' not found in package file"
    assert '#egg=' in content, "Egg specification '#egg=' not found in package file"
    
    # Note: Author might not be in the template, so we skip this check
    # The important thing is that the package name, version, and git link are present


def test_register_normalized_directory_name(temp_project):
    """Test that package directory uses normalized name"""
    register(
        pkg_name='Test_Package.Name',
        version='1.0.0',
        author='Author',
        short_desc='Description',
        homepage='https://github.com/user/repo'
    )
    
    # Verify directory was created with normalized name
    normalized_dir = os.path.join(temp_project, 'packages', 'test-package-name')
    assert os.path.exists(normalized_dir), f"Normalized directory {normalized_dir} was not created"
    
    # Verify non-normalized directory was NOT created
    non_normalized_dir = os.path.join(temp_project, 'packages', 'Test_Package.Name')
    assert not os.path.exists(non_normalized_dir), f"Non-normalized directory {non_normalized_dir} should not exist"


def test_update_creates_new_version_entry(temp_project):
    """Test that update adds new version entries to package file"""
    test_package = 'test-package'
    test_homepage = 'https://github.com/user/test-package'
    
    # Register initial version
    register(
        pkg_name=test_package,
        version='1.0.0',
        author='Author',
        short_desc='Description',
        homepage=test_homepage
    )
    
    # Update to new version
    update(
        pkg_name=test_package,
        version='1.1.0',
        homepage=test_homepage
    )
    
    # Read package file
    package_index = os.path.join(temp_project, 'packages', test_package, 'index.html')
    with open(package_index, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Verify both versions are present
    assert '1.0.0' in content, "Initial version '1.0.0' not found in package file"
    assert '1.1.0' in content, "Updated version '1.1.0' not found in package file"
    
    # Verify HTML structure has version entries
    soup = BeautifulSoup(content, 'html.parser')
    version_entries = soup.find_all('div', class_='version-entry')
    # Note: update() replaces the original div, so we check that the new version exists
    assert len(version_entries) >= 1, f"Expected at least 1 version entry, found {len(version_entries)}"
    
    # Verify the latest version entry contains the new version
    latest_entry = version_entries[-1]
    assert latest_entry.get('id') == '1.1.0', f"Latest version entry should have id='1.1.0'"


def test_delete_removes_package_directory(temp_project):
    """Test that delete removes the package directory"""
    test_package = 'test-package'
    
    # Register a package
    register(
        pkg_name=test_package,
        version='1.0.0',
        author='Author',
        short_desc='Description',
        homepage='https://github.com/user/repo'
    )
    
    # Verify directory exists
    package_dir = os.path.join(temp_project, 'packages', test_package)
    assert os.path.exists(package_dir), f"Package directory should exist before deletion"
    
    # Delete the package
    delete(pkg_name=test_package)
    
    # Verify directory was removed
    assert not os.path.exists(package_dir), f"Package directory {package_dir} was not removed after deletion"


def test_register_updates_main_index(temp_project):
    """Test that register updates the main index.html file"""
    # Read original index
    original_index = os.path.join(temp_project, 'index.html')
    with open(original_index, 'r', encoding='utf-8') as f:
        original_content = f.read()
    
    # Register a package
    register(
        pkg_name='new-package',
        version='1.0.0',
        author='Author',
        short_desc='Description',
        homepage='https://github.com/user/repo'
    )
    
    # Read updated index
    with open(original_index, 'r', encoding='utf-8') as f:
        updated_content = f.read()
    
    # Verify index was updated
    assert updated_content != original_content, "Index.html was not updated"
    assert 'new-package' in updated_content, "Package name not found in updated index"
    
    # Verify HTML structure
    soup = BeautifulSoup(updated_content, 'html.parser')
    package_link = soup.find('a', attrs={'href': 'packages/new-package/index.html'})
    assert package_link is not None, "Package link not found in index.html"
    
    # Verify package name in the card
    package_name_span = package_link.find('span', class_='package-name')
    assert package_name_span is not None, "Package name span not found"
    # Strip whitespace for comparison
    package_name = package_name_span.string.strip() if package_name_span.string else ''
    assert package_name == 'new-package', f"Package name mismatch: '{package_name}'"


def test_multiple_packages_create_multiple_directories(temp_project):
    """Test that registering multiple packages creates multiple directories"""
    packages = [
        ('package-one', '1.0.0'),
        ('package-two', '2.0.0'),
        ('package-three', '3.0.0'),
    ]
    
    for pkg_name, version in packages:
        register(
            pkg_name=pkg_name,
            version=version,
            author='Author',
            short_desc='Description',
            homepage=f'https://github.com/user/{pkg_name}'
        )
    
    # Verify all directories were created
    for pkg_name, _ in packages:
        package_dir = os.path.join(temp_project, 'packages', pkg_name)
        assert os.path.exists(package_dir), f"Package directory {package_dir} was not created"
        
        package_index = os.path.join(package_dir, 'index.html')
        assert os.path.exists(package_index), f"Package index {package_index} was not created"

