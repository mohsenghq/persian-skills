#!/usr/bin/env python3
"""Inline style.css (with base64 fonts) and every <script src> of <deck>/src/index.html into one
offline HTML file. Usage: build.py <deck-dir> [output-name.html]
Default output: <deck-dir>/dist/presentation.html"""
import base64
import pathlib
import re
import sys

if len(sys.argv) < 2:
    sys.exit(__doc__)
ROOT = pathlib.Path(sys.argv[1]).resolve()
SRC = ROOT / "src"
OUT = ROOT / "dist" / (sys.argv[2] if len(sys.argv) > 2 else "presentation.html")


def read(rel):
    return (SRC / rel).resolve().read_text(encoding="utf-8")


def inline_fonts(css):
    def repl(m):
        data = base64.b64encode((SRC / m.group(1)).resolve().read_bytes()).decode()
        return "url(data:font/woff2;base64," + data + ")"
    return re.sub(r"url\('([^']+\.woff2)'\)", repl, css)


html = read("index.html")
html = html.replace('<link rel="stylesheet" href="style.css">', "<style>\n" + inline_fonts(read("style.css")) + "\n</style>")
html = re.sub(r'<script src="([^"]+)"></script>',
              lambda m: "<script>\n" + read(m.group(1)).replace("</script", "<\\/script") + "\n</script>", html)
OUT.parent.mkdir(exist_ok=True)
OUT.write_text(html, encoding="utf-8")
print(OUT, OUT.stat().st_size // 1024, "KB")
