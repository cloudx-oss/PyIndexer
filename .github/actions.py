import os
from src.register import register
from src.delete import delete

def main():
    action = os.environ.get('PKG_ACTION')

    if action == 'REGISTER':
        print(f'registering {os.environ["PKG_NAME"]} {os.environ["PKG_VERSION"]}')
        print(f'author={os.environ["PKG_AUTHOR"]}')
        print(f'short_desc={os.environ["PKG_SHORT_DESC"]}')
        print(f'homepage={os.environ["PKG_HOMEPAGE"]}')
        register(
            pkg_name=os.environ['PKG_NAME'],
            version=os.environ['PKG_VERSION'],
            author=os.environ['PKG_AUTHOR'],
            short_desc=os.environ['PKG_SHORT_DESC'],
            homepage=os.environ['PKG_HOMEPAGE'],
        )
    elif action == 'DELETE':
        delete(pkg_name=os.environ['PKG_NAME'])

if __name__ == '__main__':
    main()