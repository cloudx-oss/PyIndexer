"""
Manual test script for pip install and upgrade.

This script helps you manually test pip install and upgrade commands.
Run this script to start a local HTTP server and test pip commands.

NOTE: This test is SKIPPED by default to avoid blocking automated test runs.
To run it manually, use:
    RUN_MANUAL_TESTS=1 pytest tests/integration/test_pip_manual.py -s

Or better yet, use the helper script:
    python scripts/test_pip_server.py

Then in another terminal, run:
    python -m pip install <package> --extra-index-url http://localhost:8000/packages/
"""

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
        """Log server requests"""
        print(f"[SERVER] {format % args}")


@pytest.fixture(scope="module")
def test_server():
    """Start a local HTTP server for manual testing"""
    # Use a temporary directory
    temp_dir = tempfile.mkdtemp()
    original_dir = os.getcwd()
    
    # Copy necessary files
    # tests/integration/test_pip_manual.py -> tests/integration -> tests -> project_root
    project_root = Path(__file__).parent.parent.parent
    files_to_copy = ['index.html', 'src']
    
    for item in files_to_copy:
        src = project_root / item
        if src.exists():
            if src.is_dir():
                shutil.copytree(src, Path(temp_dir) / item, dirs_exist_ok=True)
            else:
                shutil.copy2(src, Path(temp_dir) / item)
    
    os.makedirs(os.path.join(temp_dir, 'packages'), exist_ok=True)
    os.chdir(temp_dir)
    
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
    
    time.sleep(0.5)
    
    base_url = f'http://localhost:{port}'
    
    print(f"\n{'='*70}")
    print(f"Test server started at: {base_url}")
    print(f"Test directory: {temp_dir}")
    print(f"\nTo test pip install, run:")
    print(f"  python -m pip install <package> --extra-index-url {base_url}/packages/")
    print(f"  python -m pip install <package> --upgrade --extra-index-url {base_url}/packages/")
    print(f"{'='*70}\n")
    
    yield base_url, temp_dir
    
    server.shutdown()
    server.server_close()
    os.chdir(original_dir)
    shutil.rmtree(temp_dir)


@pytest.mark.skipif(
    os.environ.get('RUN_MANUAL_TESTS', '').lower() not in ('1', 'true', 'yes'),
    reason="Manual test - set RUN_MANUAL_TESTS=1 to run"
)
def test_manual_pip_test(test_server):
    """Manual test - register a package and test pip commands
    
    This test is skipped by default. To run it:
        RUN_MANUAL_TESTS=1 pytest tests/integration/test_pip_manual.py -s
    
    Or use the helper script instead:
        python tests/integration/pip_server_helper.py
    """
    base_url, temp_dir = test_server
    
    # Ensure we're in the temp directory
    os.chdir(temp_dir)
    
    # Verify index.html exists (template is now in cfg.py, no file needed)
    assert os.path.exists('index.html'), f"index.html not found in {temp_dir}"
    
    # Example: Register a test package
    # Replace with your actual package details
    test_package = 'test-pkg'
    test_repo = 'https://github.com/user/test-pkg'
    
    print(f"\nRegistering package: {test_package}")
    register(
        pkg_name=test_package,
        version='1.0.0',
        author='Test Author',
        short_desc='Test package for manual testing',
        homepage=test_repo
    )
    
    print(f"Package registered. Package page: {base_url}/packages/{test_package}/")
    print(f"\nNow you can test:")
    print(f"  python -m pip install {test_package} --extra-index-url {base_url}/packages/")
    print(f"\nPress Enter to continue with upgrade test...")
    
    # Wait for user input (only in manual mode)
    try:
        input()
    except (EOFError, KeyboardInterrupt):
        print("\nSkipping interactive input...")
    
    # Update to newer version
    update(
        pkg_name=test_package,
        version='1.1.0',
        homepage=test_repo
    )
    
    print(f"Package updated to version 1.1.0")
    print(f"\nNow you can test upgrade:")
    print(f"  python -m pip install {test_package} --upgrade --extra-index-url {base_url}/packages/")
    print(f"\nServer will keep running. Press Ctrl+C to stop.")
    
    # Keep server running for manual testing
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping server...")

