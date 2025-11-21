import re

def normalize(name):
    """From PEP503: https://www.python.org/dev/peps/pep-0503/"""
    return re.sub(r'[-_.]+', '-', name).lower()

def normalize_version(version):
    version = version.lower()
    return version[1:] if version.startswith('v') else version

def is_stable(version):
    return not ('dev' in version or 'a' in version or 'b' in version or 'rc' in version)

def package_exists(soup, package_name):
    package_ref = f'packages/{package_name}/index.html'
    for anchor in soup.find_all('a', class_='card'):
        if anchor.get('href') == package_ref:
            return True
    return False

def transform_github_url(input_url):
    # Split the input URL to extract relevant information
    parts = input_url.rstrip('/').split('/')
    username, repo = parts[-2], parts[-1]
    
    # Create the raw GitHub content URL
    raw_url = f'https://github.com/{username}/{repo}/blob/main/README.md'
    return raw_url
