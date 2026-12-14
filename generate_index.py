#!/usr/bin/env python3
"""Rigenera index.html con i file visibili tracciati nel repository."""

import os
import subprocess
from collections import defaultdict
from html import escape
from pathlib import Path
from urllib.parse import quote_from_bytes


ROOT = Path(__file__).resolve().parent
INDEX = ROOT / "index.html"


def tracked_files():
    result = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=ROOT,
        check=True,
        stdout=subprocess.PIPE,
    )
    excluded = {INDEX.name, Path(__file__).name}
    for entry in set(result.stdout.split(b"\0")) - {b""}:
        path = Path(os.fsdecode(entry))
        if path.as_posix() in excluded or any(part.startswith(".") for part in path.parts):
            continue
        if (ROOT / path).is_file() and not (ROOT / path).is_symlink():
            yield path


def render_index(paths):
    folders = defaultdict(list)
    for path in sorted(paths, key=lambda path: (path.as_posix().casefold(), path.as_posix())):
        folders[path.parent].append(path)

    sections = []
    for folder in sorted(folders, key=lambda path: (path.as_posix().casefold(), path.as_posix())):
        title = "File principali" if folder == Path(".") else folder.as_posix()
        links = []
        for path in folders[folder]:
            url = "./" + quote_from_bytes(os.fsencode(path.as_posix()))
            links.append(f'      <li><a href="{url}">{escape(path.name)}</a></li>')
        sections.append("\n".join([
            "  <section>",
            f"    <h2>{escape(title)}</h2>",
            "    <ul>",
            *links,
            "    </ul>",
            "  </section>",
        ]))

    content = "\n".join(sections) or "  <p>Nessun file da mostrare.</p>"
    return f"""<!doctype html>
<html lang="it">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Indice dei file</title>
  <style>
    :root {{ color-scheme: light dark; font-family: system-ui, sans-serif; }}
    body {{ margin: 0; line-height: 1.5; }}
    main {{ max-width: 48rem; margin: 0 auto; padding: 2rem 1rem; }}
    h1 {{ margin: 0; font-size: 2rem; }}
    h2 {{ margin: 0 0 .5rem; font-size: 1.125rem; }}
    section {{ margin-top: 1.5rem; border-top: 1px solid GrayText; padding-top: 1rem; }}
    h2, a {{ overflow-wrap: anywhere; }}
    ul {{ margin: 0; padding-left: 1.5rem; }}
    li + li {{ margin-top: .25rem; }}
  </style>
</head>
<body>
<main>
  <h1>Indice dei file</h1>
{content}
</main>
</body>
</html>
"""


if __name__ == "__main__":
    INDEX.write_text(render_index(tracked_files()), encoding="utf-8", errors="replace")
