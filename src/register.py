import os
from bs4 import BeautifulSoup
from src.cfg import INDEX_FILE, PKG_TEMPLATE_HTML, INDEX_CARD_HTML
from src.utils import normalize, normalize_version, package_exists, transform_github_url
from src.update import update

def register(pkg_name, version, author, short_desc, homepage):
    link = f'git+{homepage}@{version}'
    long_desc = transform_github_url(homepage)
    
    # Read the index file
    with open(INDEX_FILE, encoding='utf-8') as html_file:
        soup = BeautifulSoup(html_file, 'html.parser')
    
    norm_pkg_name = normalize(pkg_name)
    norm_version = normalize_version(version)

    if package_exists(soup, norm_pkg_name):
        return update(pkg_name, version, homepage)

    # Create new package card
    placeholder_card = BeautifulSoup(INDEX_CARD_HTML, 'html.parser')
    new_package = placeholder_card.find('a')
    new_package['href'] = f'packages/{norm_pkg_name}/index.html'
    
    # Update package information
    name_span = new_package.find('span', class_='package-name')
    name_span.string = pkg_name
    
    version_span = new_package.find('span', class_='version')
    version_span.string = norm_version
    
    desc_span = new_package.find('span', class_='description')
    desc_span.string = short_desc

    # Add to card container
    card_container = soup.find('div', class_='card-container')
    if not card_container:
        card_container = soup.find('h6', class_='text-header').parent
    
    card_container.append(new_package)

    # Save updated index
    with open(INDEX_FILE, 'w', encoding='utf-8') as index:
        index.write(soup.prettify())

    # Create package page from template
    template = PKG_TEMPLATE_HTML

    # Replace template placeholders
    replacements = {
        '_package_name': pkg_name,
        '_norm_version': norm_version,
        '_version': version,
        '_link': f'{link}#egg={norm_pkg_name}-{norm_version}',
        '_homepage': homepage,
        '_author': author,
        '_long_description': long_desc,
        '_latest_main': version
    }
    
    for key, value in replacements.items():
        template = template.replace(key, value)

    # Create package directory and save package page
    os.makedirs(f'packages/{norm_pkg_name}', exist_ok=True)
    package_index = f'packages/{norm_pkg_name}/index.html'
    with open(package_index, 'w', encoding='utf-8') as f:
        f.write(template)

