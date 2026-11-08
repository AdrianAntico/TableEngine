"""Select a supported installed Chromium browser without a personal path."""
import os
from pathlib import Path
import shutil


def browser_executable():
    explicit = os.environ.get("TABLEENGINE_BROWSER")
    if explicit:
        if not Path(explicit).is_file():
            raise RuntimeError("TABLEENGINE_BROWSER is not an executable file")
        return Path(explicit)
    candidates = [shutil.which(n) for n in ("chromium", "chromium-browser", "google-chrome", "chrome", "msedge")]
    for root in (os.environ.get("PROGRAMFILES"), os.environ.get("PROGRAMFILES(X86)"), os.environ.get("LOCALAPPDATA")):
        if root:
            candidates += [str(Path(root)/"Google/Chrome/Application/chrome.exe"), str(Path(root)/"Microsoft/Edge/Application/msedge.exe")]
    candidates += ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
    for path in candidates:
        if path and Path(path).is_file():
            return Path(path)
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            path = Path(p.chromium.executable_path)
        if path.is_file():
            return path
    except ImportError:
        pass
    raise RuntimeError("No supported browser found; set TABLEENGINE_BROWSER")


if __name__ == "__main__":
    print(browser_executable())
