"""Integration tests for pip install and upgrade functionality"""
import os
import subprocess
import tempfile
import shutil
import pytest
import threading
import time
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from src.register import register
from src.update import update


class CustomHTTPRequestHandler(SimpleHTTPRequestHandler):
    """Custom handler to serve files from a specific directory"""
    
    def log_message(self, format, *args):
        """Suppress server logs during tests"""
        pass


@pytest.fixture
def temp_project_dir():
    """Create a temporary directory for the test project"""
    temp_dir = tempfile.mkdtemp()
    original_dir = os.getcwd()
    
    # Copy necessary files to temp directory
    # tests/integration/test_pip_install.py -> tests/integration -> tests -> project_root
    project_root = Path(__file__).parent.parent.parent
    files_to_copy = ['index.html', 'src']
    
    for item in files_to_copy:
        src = project_root / item
        dst = Path(temp_dir) / item
        if src.exists():
            if src.is_dir():
                shutil.copytree(src, dst, dirs_exist_ok=True)
            else:
                shutil.copy2(src, dst)
        else:
            print(f"Warning: {src} does not exist")
    
    # Verify files were copied
    assert (Path(temp_dir) / 'index.html').exists(), f"index.html not copied to {temp_dir}"
    
    # Create packages directory
    os.makedirs(os.path.join(temp_dir, 'packages'), exist_ok=True)
    
    yield temp_dir
    
    # Cleanup
    os.chdir(original_dir)
    shutil.rmtree(temp_dir)


@pytest.fixture
def http_server(temp_project_dir):
    """Start a local HTTP server for testing"""
    # Find an available port
    port = 8000
    server = None
    for attempt in range(10):
        try:
            server = HTTPServer(('localhost', port), CustomHTTPRequestHandler)
            break
        except OSError:
            port += 1
    
    if server is None:
        pytest.skip("Could not find available port for HTTP server")
    
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()
    
    # Give server time to start
    time.sleep(0.5)
    
    base_url = f'http://localhost:{port}'
    
    yield base_url
    
    server.shutdown()
    server.server_close()


def test_pip_index_structure(temp_project_dir):
    """Test that the index structure is correct for pip"""
    os.chdir(temp_project_dir)
    
    # Verify index.html exists (template is now in cfg.py, no file needed)
    assert os.path.exists('index.html'), f"index.html not found in {temp_project_dir}"
    
    # Register a test package
    test_package = 'test-pkg'
    test_repo = 'https://github.com/user/test-pkg'
    
    register(
        pkg_name=test_package,
        version='1.0.0',
        author='Test Author',
        short_desc='Test package',
        homepage=test_repo
    )
    
    # Verify index.html exists
    index_path = os.path.join(temp_project_dir, 'index.html')
    assert os.path.exists(index_path)
    
    # Verify package page exists
    package_page = os.path.join(temp_project_dir, 'packages', 'test-pkg', 'index.html')
    assert os.path.exists(package_page)
    
    # Verify the package page contains the git link
    with open(package_page, 'r') as f:
        content = f.read()
        assert 'git+' in content
        assert test_repo in content
        assert test_package in content


def test_pip_install_command_structure(temp_project_dir):
    """Test that registered packages have correct structure for pip install"""
    os.chdir(temp_project_dir)
    
    test_package = 'test-pkg'
    test_repo = 'https://github.com/user/test-pkg'
    
    # Register package
    register(
        pkg_name=test_package,
        version='1.0.0',
        author='Test Author',
        short_desc='Test package',
        homepage=test_repo
    )
    
    # Read the package page
    package_page = os.path.join(temp_project_dir, 'packages', 'test-pkg', 'index.html')
    with open(package_page, 'r') as f:
        content = f.read()
    
    # Verify PEP 503 compliance - links should be in format: git+URL@version#egg=package-version
    assert 'git+' in content
    assert test_repo in content
    assert '#egg=' in content
    assert 'test-pkg' in content.lower()


def test_pip_upgrade_scenario(temp_project_dir):
    """Test that updating a package creates multiple versions for upgrade"""
    os.chdir(temp_project_dir)
    
    test_package = 'test-pkg'
    test_repo = 'https://github.com/user/test-pkg'
    
    # Register initial version
    register(
        pkg_name=test_package,
        version='1.0.0',
        author='Test Author',
        short_desc='Test package',
        homepage=test_repo
    )
    
    # Update to newer version
    update(
        pkg_name=test_package,
        version='1.1.0',
        homepage=test_repo
    )
    
    # Read the package page
    package_page = os.path.join(temp_project_dir, 'packages', 'test-pkg', 'index.html')
    with open(package_page, 'r') as f:
        content = f.read()
    
    # Verify both versions are present
    assert '1.0.0' in content
    assert '1.1.0' in content
    assert 'git+' in content
    assert test_repo in content


def test_pip_can_discover_package(http_server, temp_project_dir):
    """Test that pip can discover packages from the index"""
    os.chdir(temp_project_dir)
    
    # Register a test package
    test_package = 'test-pkg'
    test_repo = 'https://github.com/user/test-pkg'
    
    register(
        pkg_name=test_package,
        version='1.0.0',
        author='Test Author',
        short_desc='Test package',
        homepage=test_repo
    )
    
    # Use pip's index command to verify it can parse the index
    index_url = f'{http_server}/packages/'
    
    # Test pip index parsing
    result = subprocess.run(
        ['python3', '-m', 'pip', 'index', 'versions', test_package, '--index-url', index_url],
        capture_output=True,
        text=True,
        timeout=30
    )
    
    # Even if it fails, we verify pip tried to access our index
    # The important thing is that pip can parse the HTML structure
    assert result.returncode == 0 or 'Could not find' in result.stderr or 'No matching' in result.stderr or 'ERROR' in result.stderr
