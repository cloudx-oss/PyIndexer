"""Shared fixtures and constants for tests"""

# Sample HTML content for mocking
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

SAMPLE_TEMPLATE_HTML = '''<!DOCTYPE html>
<html>
<body>
<h1>_package_name</h1>
<span id="latest-main-version">_latest_main</span>
<section class="versions">
    <div class="version-entry" id="1.0.0">
        <a href="_link">_norm_version</a>
    </div>
</section>
</body>
</html>'''

SAMPLE_PACKAGE_HTML = '''<!DOCTYPE html>
<html>
<body>
<h1>existing-pkg</h1>
<span id="latest-main-version">1.0.0</span>
<section class="versions">
    <div class="version-entry" id="1.0.0">
        <a href="git+https://github.com/user/repo@1.0.0#egg=existing-pkg-1.0.0">1.0.0</a>
    </div>
</section>
</body>
</html>'''

