https://medical-image-computing-suite.github.io/

## Extension guides

The source of truth for each extension user guide is
`medics-ext-*/docs/user-guide.md` in that extension's repository. From this
workspace, render the Markdown pages and copy any guide images into this Pages
repository with:

```bash
python Medical-Image-Computing-Suite.github.io/tools/build-extension-docs.py
python Medical-Image-Computing-Suite.github.io/tools/build-search-index.py
```

The renderer requires [Python-Markdown](https://python-markdown.github.io/)
and the search index builder requires Beautiful Soup (`python -m pip install Markdown beautifulsoup4`). Commit the Markdown changes to the relevant
extension repositories and the generated HTML/assets/index to this repository
to publish the pages.
