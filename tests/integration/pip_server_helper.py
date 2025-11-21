#!/usr/bin/env python3
"""
Helper script to test pip install and upgrade with a local server.

This script:
1. Starts a local HTTP server
2. Allows you to register/update packages
3. Provides pip commands to test installation

Usage:
    python tests/integration/pip_server_helper.py
    # Or from project root:
    python -m tests.integration.pip_server_helper
"""

import os
import sys
import threading
import time
import http.server
import socketserver
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.register import register
from src.update import update


class CustomHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    """Custom handler with logging"""
    
    def log_message(self, format, *args):
        """Log requests"""
        print(f"[SERVER] {format % args}")


def start_server(port=8000):
    """Start HTTP server"""
    handler = CustomHTTPRequestHandler
    httpd = socketserver.TCPServer(("", port), handler)
    
    print(f"Starting server on port {port}...")
    server_thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    server_thread.start()
    
    return httpd, f"http://localhost:{port}"


def main():
    """Main function"""
    print("="*70)
    print("PyIndexer - Local Test Server")
    print("="*70)
    
    # Change to project root
    os.chdir(project_root)
    
    # Start server
    httpd, base_url = start_server()
    
    print(f"\n✓ Server running at: {base_url}")
    print(f"✓ Index URL: {base_url}/packages/")
    print(f"\nExample pip commands:")
    print(f"  python -m pip install <package> --extra-index-url {base_url}/packages/")
    print(f"  python -m pip install <package> --upgrade --extra-index-url {base_url}/packages/")
    print("\n" + "="*70)
    
    # Example: Register a test package
    print("\nExample: Registering a test package...")
    try:
        register(
            pkg_name='test-pkg',
            version='1.0.0',
            author='Test Author',
            short_desc='Test package',
            homepage='https://github.com/user/test-pkg'
        )
        print("✓ Package 'test-pkg' registered")
        print(f"  Package page: {base_url}/packages/test-pkg/")
        
        # Update example
        update(
            pkg_name='test-pkg',
            version='1.1.0',
            homepage='https://github.com/user/test-pkg'
        )
        print("✓ Package 'test-pkg' updated to version 1.1.0")
        
    except Exception as e:
        print(f"Error registering package: {e}")
    
    print("\n" + "="*70)
    print("Server is running. Press Ctrl+C to stop.")
    print("="*70 + "\n")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\nStopping server...")
        httpd.shutdown()
        httpd.server_close()
        print("Server stopped.")


if __name__ == "__main__":
    main()

