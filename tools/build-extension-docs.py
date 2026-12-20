#!/usr/bin/env python3
"""Render extension Markdown guides into this GitHub Pages site.

Run from the workspace root or the Pages repository:
    python Medical-Image-Computing-Suite.github.io/tools/build-extension-docs.py
    python tools/build-extension-docs.py --workspace-root ..

Markdown remains the source of truth in each medics-ext-* repository. This
script copies rendered HTML and guide images into the Pages checkout.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
from pathlib import Path

import markdown


# Guides temporarily withheld from the public Pages site while their UI
# documentation is being completed. Source Markdown remains in each repo.
WITHHELD_EXTENSIONS = {"dl-models", "measurement", "toolsets"}
STATIC_NAV = [
    ("Basics", [("interface", "Interface & components"), ("settings", "Settings & preferences")]),
    ("Features", [("toolboxes", "Toolboxes"), ("ai-assistant", "AI assistant")]),
]


def slugify(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")


def page_template(title: str, description: str, body: str, pages: list[tuple[str, str]], current: str) -> str:
    def links(items: list[tuple[str, str]], prefix: str = "") -> str:
        return "".join(
            f'<li><a{(" class=is-current" if slug == current else "")} href="{prefix}{slug}.html">{html.escape(name)}</a></li>'
            for slug, name in items
        )

    nav = '<div class="docs-side__group">Getting started</div><ul><li><a href="../document.html">Overview</a></li></ul>'
    for group, items in STATIC_NAV:
        nav += f'<div class="docs-side__group">{group}</div><ul>{links(items)}</ul>'
    nav += f'<div class="docs-side__group">Official Extensions</div><ul>{links(pages)}</ul>'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(title)} — MedICS Documentation</title>
  <meta name="description" content="{html.escape(description, quote=True)}" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="../css/style.css" />
  <link rel="stylesheet" href="../css/docs.css" />
  <link rel="icon" href="../icon/icon.ico" sizes="any" />
  <link rel="icon" type="image/png" href="../icon/icon.png" />
  <script src="../js/site.js" defer></script>
</head>
<body class="docs-body">
  <header class="nav" id="site-nav"></header>
  <div class="docs-shell container">
    <aside class="docs-side"><div class="docs-side__title">Documentation</div>
      <nav>{nav}</nav>
    </aside>
    <main class="docs-main">
      <header class="docs-hero"><div class="tag">Documents · Official Extensions</div><h1>{html.escape(title)}</h1><p>{html.escape(description)}</p></header>
      <article class="docs-content">{body}</article>
      <nav class="docs-pager"><a href="../extensions.html">← All extensions</a></nav>
    </main>
  </div>
</body>
</html>
'''


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace-root", type=Path, help="Directory containing medics-ext-* and the Pages repository")
    args = parser.parse_args()
    site = Path(__file__).resolve().parents[1]
    workspace = (args.workspace_root or site.parent).resolve()
    extensions: list[tuple[str, str, str, str, Path]] = []
    for source in sorted(workspace.glob("medics-ext-*")):
        manifest_path = next(source.rglob("extension.json"), None)
        guide = source / "docs" / "user-guide.md"
        if not manifest_path or not guide.is_file():
            continue
        manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
        name = manifest["name"]
        slug = slugify(source.name.removeprefix("medics-ext-"))
        if slug in WITHHELD_EXTENSIONS:
            continue
        description = manifest.get("description", f"User guide for {name}.")
        extensions.append((slug, name, description, source.name, guide))

    pages = [(slug, name) for slug, name, *_ in extensions]
    for slug, name, description, source_name, guide in extensions:
        text = guide.read_text(encoding="utf-8")
        # Keep source-local image references while relocating the binaries to
        # the standard Pages image tree.
        images = guide.parent / "images"
        if images.exists():
            image_target = site / "assets" / "img" / "extensions" / slug
            for image in images.rglob("*"):
                if image.is_file():
                    relative = image.relative_to(images)
                    destination = image_target / relative
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(image, destination)
                    text = text.replace(f"images/{relative.as_posix()}", f"../assets/img/extensions/{slug}/{relative.as_posix()}")
        body = markdown.markdown(text, extensions=["extra", "toc", "sane_lists"])
        destination = site / "docs" / f"{slug}.html"
        destination.write_text(page_template(name, description, body, pages, slug), encoding="utf-8")
        print(f"{source_name}/docs/user-guide.md -> {destination.relative_to(site)}")


if __name__ == "__main__":
    main()
