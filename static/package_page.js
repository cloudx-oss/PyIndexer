function openLinkInNewTab(link) {
  window.open(link, '_blank');
}

function load_readme(version, scroll_to_div=false){
  addDynamicClickDelegation(`${version}`);

  let urlVersion = url_readme_main.replace('main', version);
  fetch(urlVersion)
  .then(response => {
      if (!response.ok) {
          if (response.status == 404) {
            return 'No README found for this version';
          }
          throw new Error(`Failed to fetch content. Status code: ${response.status}`);
      }
      return response.text();
  })
  .then(markupContent => {
    const contentDivs = document.querySelectorAll('.versions div');
    contentDivs.forEach(div => div.classList.remove('selected'));

    document.getElementById(version).classList.add('selected');
    document.getElementById('markdown-container').innerHTML = marked.parse(markupContent);
    if (scroll_to_div) {
      // document.getElementById('description_pkg').scrollIntoView();
      history.replaceState(null, null, '#'+version);
    }
  })
  .catch(error => {
      console.error('Error:', error.message);
  });
}

function warn_unsafe() {
  document.getElementById('installdanger').hidden = false;
  document.getElementById('installcmd').hidden = true;
}

function redirectToIndex() {
  window.location.href = "../index.html";
}

function addDynamicClickDelegation(parentId) {
  const parentDiv = document.getElementById(parentId);

  if (parentDiv) {
      parentDiv.addEventListener('click', function (event) {
          if (event.target !== this) {
              event.stopPropagation();
              this.click(); // Trigger the parent div's onclick function
          }
      });
  }
}

function removeHrefFromAnchors() {
  var versionsSection = document.getElementById('versions');
  if (versionsSection) {
      var anchors = versionsSection.getElementsByTagName('a');
      for (var i = 0; i < anchors.length; i++) {
          anchors[i].removeAttribute('href');
      }
  }
}

function tokenizeVersion(version) {
  return version
    .split(/[\.-]/)
    .filter(Boolean)
    .reduce(function (tokens, part) {
      var matches = part.match(/[A-Za-z]+|[0-9]+/g);
      if (!matches) {
        tokens.push(part);
        return tokens;
      }
      matches.forEach(function (match) {
        var numeric = Number(match);
        tokens.push(isNaN(numeric) ? match.toLowerCase() : numeric);
      });
      return tokens;
    }, []);
}

function compareVersionStrings(a, b) {
  if (!a && !b) {
    return 0;
  }
  if (!a) {
    return -1;
  }
  if (!b) {
    return 1;
  }

  if (typeof Intl !== 'undefined' && typeof Intl.Collator === 'function') {
    try {
      if (!compareVersionStrings._collator) {
        compareVersionStrings._collator = new Intl.Collator(undefined, { numeric: true, sensitivity: 'base' });
      }
      return compareVersionStrings._collator.compare(a, b);
    } catch (error) {
      // Fallback to manual comparison below.
    }
  }

  var tokensA = tokenizeVersion(a);
  var tokensB = tokenizeVersion(b);
  var maxLength = Math.max(tokensA.length, tokensB.length);

  for (var i = 0; i < maxLength; i++) {
    var tokenA = tokensA[i];
    var tokenB = tokensB[i];

    if (tokenA === undefined) {
      return -1;
    }
    if (tokenB === undefined) {
      return 1;
    }

    var bothNumbers = typeof tokenA === 'number' && typeof tokenB === 'number';
    if (bothNumbers) {
      if (tokenA !== tokenB) {
        return tokenA - tokenB;
      }
      continue;
    }

    var stringA = String(tokenA);
    var stringB = String(tokenB);
    if (stringA === stringB) {
      continue;
    }
    return stringA > stringB ? 1 : -1;
  }

  return 0;
}

function extractVersionFromEntry(entry) {
  if (!entry) {
    return '';
  }
  if (entry.dataset && entry.dataset.version) {
    return entry.dataset.version.trim();
  }
  if (entry.id) {
    return entry.id.trim();
  }
  var link = entry.querySelector('a');
  return link ? link.textContent.trim() : '';
}

function sortVersionsDescending() {
  var versionsSection = document.getElementById('versions');
  if (!versionsSection) {
    return;
  }

  var entries = Array.from(versionsSection.children);
  if (entries.length === 0) {
    return;
  }

  entries
    .sort(function (a, b) {
      var versionA = extractVersionFromEntry(a);
      var versionB = extractVersionFromEntry(b);
      return compareVersionStrings(versionB, versionA);
    })
    .forEach(function (entry) {
      versionsSection.appendChild(entry);
    });
}

function updateLatestVersionBadge() {
  var badge = document.getElementById('latest-version');
  if (!badge) {
    return;
  }

  var latestMainSpan = document.getElementById('latest-main-version');
  var latestVersionFromMetadata = latestMainSpan ? latestMainSpan.textContent.trim() : '';

  var versionsSection = document.getElementById('versions');
  var firstVersionEntry = versionsSection && versionsSection.children.length > 0 ? versionsSection.children[0] : null;
  var latestVersionFromList = extractVersionFromEntry(firstVersionEntry);

  var latestVersion = latestVersionFromMetadata || latestVersionFromList;
  if (latestVersion) {
    badge.textContent = latestVersion;
    badge.dataset.version = latestVersion;
  }
}

function initializePackagePage() {
  sortVersionsDescending();
  updateLatestVersionBadge();
  removeHrefFromAnchors();
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initializePackagePage);
} else {
  initializePackagePage();
}
