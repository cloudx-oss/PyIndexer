import os
from bs4 import BeautifulSoup
from src.cfg import INDEX_FILE
from src.utils import normalize, package_exists

def delete(pkg_name):
    with open(INDEX_FILE, encoding='utf-8') as html_file:
        soup = BeautifulSoup(html_file, 'html.parser')
    
    norm_pkg_name = normalize(pkg_name)

    if not package_exists(soup, norm_pkg_name):
        raise ValueError(f'Package {norm_pkg_name} does not exist')

    # Remove package directory and files
    package_dir = f'packages/{norm_pkg_name}'
    if os.path.exists(package_dir):
        import shutil
        shutil.rmtree(package_dir)

    # Remove package card from index
    anchor = soup.find('a', class_='card', attrs={'href': f'packages/{norm_pkg_name}/index.html'})
    if anchor:
        anchor.extract()
        
    with open(INDEX_FILE, 'w', encoding='utf-8') as index:
        index.write(soup.prettify())

