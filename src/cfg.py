INDEX_FILE = 'index.html'

INDEX_CARD_HTML = '''
<a class="card" href="">
    <span class="package-name">placeholder_name</span>
    <span class="version">placeholder_version</span>
    <br/>
    <span class="description">placeholder_description</span>
</a>'''

PKG_TEMPLATE_HTML = '''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1, shrink-to-fit=no" />
  <link crossorigin="anonymous" href="https://cdnjs.cloudflare.com/ajax/libs/skeleton/2.0.4/skeleton.min.css" rel="stylesheet" />
  <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;600&display=swap" rel="stylesheet" type="text/css" />
  <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/5.15.4/css/all.min.css" rel="stylesheet" />
  <link href="../static/package_styles.css" rel="stylesheet" />
  <script src="https://code.jquery.com/jquery-latest.min.js"></script>
  <script src="../static/pypi_checker.js" type="text/javascript"></script>
  <script defer src="../static/package_page.js"></script>
  <title>CloudX Labs Python Package Index</title>
  <style>
    body {
      margin: 0;
      padding: 0;
      min-height: 100vh;
      background: linear-gradient(to bottom right, #f8f9fa, #ffffff);
      font-family: 'Montserrat', sans-serif;
      color: #2c3e50;
      line-height: 1.6;
    }
    .header {
      padding-top: 10px;
      text-align: center;
      position: relative;
    }
    .header img {
      width: 20%;
      max-width: 100%;
      margin-bottom: 5px;
    }
    .goback-button {
      position: absolute;
      left: 5px;
      top: 5px;
      background: none;
      border: none;
      cursor: pointer;
      transition: transform 0.2s ease;
    }
    .goback-button:hover {
      transform: scale(1.1);
    }
    .goback-button svg {
      width: 30px;
      height: 30px;
      filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.1));
    }
    .title {
      margin-top: 5px;
    }
    .version {
      display: inline-block;
      background: #e9ecef;
      padding: 6px 12px;
      border-radius: 20px;
      font-size: 0.9em;
      color: #495057;
      font-weight: 500;
      margin: 10px 0;
    }
    .versions {
      margin-top: 10px;
      border: 1px solid #e9ecef;
      border-radius: 8px;
      overflow: hidden;
    }
    .versions div {
      border-bottom: 1px solid #e9ecef;
    }
    .versions div:last-child {
      border-bottom: none;
    }
    .versions a {
      display: block;
      padding: 12px 16px;
      color: #1EAEDB;
      text-decoration: none;
      transition: background-color 0.2s ease;
    }
    .versions a:hover {
      background: #f8f9fa;
    }
  </style>
</head>
<body>
  <div class="container">
    <section class="header">
      <button onclick="goBack()" class="goback-button">
        <svg width="30" height="30">
          <circle cx="15" cy="15" r="12" fill="#1EAEDB" />
          <path d="M8 15l6-6v4h6v4h-6v4z" fill="white" />
        </svg>
      </button>
      <div>
        <img src="./../../logo.webp"/>
      </div>
      <h2 class="title">_package_name</h2>
    </section>
    <code style="display: block; font-family: monospace; color: black;">
      alias python=python3 # on macOS/Linux<br>
      python -m pip install _package_name --extra-index-url https://cloudx-oss.github.io/PyIndexer/packages/<br>
      python -m pip install _package_name --upgrade --extra-index-url https://cloudx-oss.github.io/PyIndexer/packages/
    </code>
    <hr/>
    <span class="version" id="latest-version">_version</span>
    <span hidden id="latest-main-version">_latest_main</span>
    <p>
      <b>Homepage:</b> <a href="_homepage" target="_blank">_homepage</a>
    </p>
    <section class="versions" id="versions">
      <div id="_version" onclick="load_readme('_version', true)">
        <a href="_link">_norm_version</a>
      </div>
    </section>
  </div>
  <script>
    function goBack() {
      if (window.history.length > 1) {
        window.history.back();
      } else {
        window.location.href = "/"; // Fallback to homepage
      }
    }
  </script>
</body>
</html>'''
