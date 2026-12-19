"""Strict MkDocs build, then every internal link, anchor, and image."""
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import posixpath
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "docs-site"
BUILD = SITE / "site"
# MkDocs writes root-relative links (the 404 page) under the site_url path.
BASE_PATH = next(
    urlsplit(line.split(":", 1)[1].strip()).path
    for line in (SITE / "mkdocs.yml").read_text(encoding="utf-8").splitlines()
    if line.startswith("site_url:")
)
BANNED = ("python-pptx", "officer", "Quarto", "quarto", "great_tables", "flextable", "reactable", "itables")


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.urls = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "a" and attrs.get("name"):
            self.ids.add(attrs["name"])
        for key in ("href", "src", "poster"):
            if attrs.get(key):
                self.urls.add(attrs[key])


def resolve(page, url):
    parts = urlsplit(url)
    if parts.scheme or parts.netloc:
        return None
    path = unquote(parts.path)
    if path.startswith(BASE_PATH):
        target = path[len(BASE_PATH):]
    elif path.startswith("/"):
        target = path.lstrip("/")
    elif path:
        target = posixpath.normpath(posixpath.join(posixpath.dirname(page), path))
    else:
        target = page
    if target.endswith("/"):
        target = posixpath.normpath(target + "index.html")
    if (BUILD / target).is_dir():
        target = posixpath.normpath(target + "/index.html")
    return target, unquote(parts.fragment)


def main():
    from code_display import verify
    subprocess.run([sys.executable, str(SITE / "generate.py"), "--check"], check=True)
    subprocess.run([sys.executable, str(SITE / "build_readme.py"), "--check"], check=True)
    subprocess.run([sys.executable, "-m", "mkdocs", "build", "--strict", "--site-dir", str(BUILD)], cwd=SITE, check=True)
    verify(BUILD)
    pages = {}
    graph = defaultdict(set)
    errors = []
    checked = 0
    for path in BUILD.rglob("*.html"):
        page = path.relative_to(BUILD).as_posix()
        html = path.read_bytes().decode("utf-8")
        for word in BANNED:
            if word in html:
                errors.append(f"{page}: names {word}")
        parsed = Links()
        parsed.feed(html)
        pages[page] = parsed
    for page, parsed in pages.items():
        for url in parsed.urls:
            ref = resolve(page, url)
            if not ref:
                continue
            target, anchor = ref
            checked += 1
            file = BUILD / target
            if not file.is_file():
                errors.append(f"{page} -> {url} (file)")
            elif anchor and target in pages and anchor not in pages[target].ids:
                errors.append(f"{page} -> {url} (fragment)")
            elif file.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".webp"} and not file.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
                errors.append(f"{page} -> {url} (png)")
            else:
                graph[page].add(target)
    seen = set()
    queue = ["index.html"]
    while queue:
        target = queue.pop()
        if target in seen:
            continue
        seen.add(target)
        queue.extend(graph[target] - seen)

    def require(path):
        if path not in seen:
            errors.append(f"Unreachable from Home: {path}")

    for path in (
        "start/r.html", "start/python.html", "gallery/real-world.html", "components/data.html",
        "components/grouping.html", "components/hierarchy.html", "components/formatting.html",
        "components/witness.html", "components/conditional.html", "components/interactive.html",
        "components/exports.html", "components/uncertainty.html", "components/footnotes.html",
        "guides/scale.html", "themes/nocturne.html", "themes/ink.html",
        "reference/r.html", "reference/python.html", "limitations.html",
    ):
        require(path)
    for theme in (SITE / "docs" / "themes").glob("*.md"):
        require("themes/" + theme.stem + ".html")
    for source in (ROOT / "man").glob("*.Rd"):
        require("rd/" + source.stem + ".html")
    prose_paths = list(SITE.rglob("*.md")) + list((ROOT / "docs").rglob("*.md"))
    prose_paths += [ROOT / "README.md", ROOT / "python" / "README.md"]
    prose = "\n".join(path.read_text(encoding="utf-8") for path in prose_paths)
    for word in BANNED:
        if word in prose:
            errors.append(f"source names {word}")
    if errors:
        raise SystemExit("\n".join(sorted(set(errors))))
    subprocess.run([sys.executable, str(Path(__file__).with_name("check_api_design.py")),
                    "--site", str(BUILD)], check=True)
    print(f"{len(pages)} HTML pages, {checked} internal references")


if __name__ == "__main__":
    main()
