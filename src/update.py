from bs4 import BeautifulSoup
from src.cfg import INDEX_FILE
import copy
from src.utils import normalize, normalize_version, package_exists, is_stable


def update(pkg_name, version, homepage):
    # Read our index first
    print(f'homepage={homepage}')
    with open(INDEX_FILE, encoding='utf-8') as html_file:
        soup = BeautifulSoup(html_file, 'html.parser')
    
    norm_pkg_name = normalize(pkg_name)
    norm_version = normalize_version(version)

    if not package_exists(soup, norm_pkg_name):
        raise ValueError(f'Package {norm_pkg_name} does not exist')

    # Change the version in the main page (only if stable)
    if is_stable(version):
        anchor = soup.find('a', attrs={'href': f'packages/{norm_pkg_name}/index.html'})
        version_span = anchor.find('span', class_='version')
        version_span.string = norm_version
        
        with open(INDEX_FILE, 'w', encoding='utf-8') as index:
            index.write(soup.prettify())

    # Update the package page
    index_file = f'packages/{norm_pkg_name}/index.html'
    with open(index_file, encoding='utf-8') as html_file:
        soup = BeautifulSoup(html_file, 'html.parser')

    # Create a new version entry
    versions_section = soup.find('section', class_='versions')
    original_div = versions_section.find_all('div')[-1]
    new_div = copy.copy(original_div)
    
    anchor = new_div.find('a')
    new_div['onclick'] = f'load_readme(\'{version}\', scroll_to_div=true);'
    new_div['id'] = version
    new_div['class'] = 'version-entry'
    
    if not is_stable(version):
        new_div['class'] += ' prerelease'
    else:
        # Update the latest main version
        main_version_span = soup.find('span', id='latest-main-version')
        main_version_span.string = version
        
    anchor.string = norm_version
    anchor['href'] = f'git+{homepage}@{version}#egg={norm_pkg_name}-{norm_version}'
    anchor['class'] = 'version-link'

    # Add the new version entry
    original_div.insert_after(new_div)

    # Save changes
    with open(index_file, 'w', encoding='utf-8') as index:
        index.write(soup.prettify())

