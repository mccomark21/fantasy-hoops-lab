"""Take the README screenshots from the live site (#263). It writes docs/images/<page>.png.

The pages are the Home page and each tool folder in publish.TOOLS, the pages that the site publishes. The script
reads them from publish.URL, the public site on GitHub Pages. So it needs no Yahoo sign-in and no local data, and it
takes no draft output (ADR 0002, note of 2026-10-28). The images show the site as the last publish left it.

Each image is the top of the page in a 1280x800 window of Playwright Chromium, in the light theme. The script waits
for the fonts before it takes the image. It stops with an error if a page does not load.
Run it with python -m fantasyhoops.docs.screenshots. Add --out <folder> to write the images to another folder.
Requirement: Chromium for Playwright (python -m playwright install chromium).
"""

import argparse
from pathlib import Path

from fantasyhoops.core import common, publish, tokens
from fantasyhoops.core.console import use_utf8_output

IMAGES = common.ROOT / "docs" / "images"
WIDTH, HEIGHT = 1280, 800  # the window of each image, in CSS pixels


def pages(url=publish.URL):
    """The pages to take, as [(image name, page URL)]: the Home page, then each tool of publish.TOOLS in menu order."""
    return [("home", url)] + [(tool, f"{url}{tool}/") for tool in publish.TOOLS]


def take(out=IMAGES, url=publish.URL):
    """Take one image of each page of pages(url) and write it to out/<name>.png. Return the paths."""
    from playwright.sync_api import sync_playwright

    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    paths = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            context = browser.new_context(viewport={"width": WIDTH, "height": HEIGHT}, color_scheme="light")
            # The theme switch of the site reads this key. "light" sets the light theme on each page.
            context.add_init_script(f"localStorage.setItem('{tokens.THEME_KEY}', 'light')")
            page = context.new_page()
            for name, address in pages(url):
                response = page.goto(address, wait_until="networkidle")
                if response is None or not response.ok:
                    status = response.status if response else "no response"
                    raise RuntimeError(f"The page {address} did not load ({status}).")
                page.evaluate("document.fonts.ready")
                path = out / f"{name}.png"
                page.screenshot(path=path)
                paths.append(path)
                print(f"{name:12} {address} -> {path}")
        finally:
            browser.close()
    return paths


def main(argv=None):
    """Take the screenshots of the live site and write them to docs/images/ (or --out)."""
    parser = argparse.ArgumentParser(description="Take the README screenshots from the live site.")
    parser.add_argument("--out", type=Path, default=IMAGES, help="the folder of the images (default: docs/images)")
    args = parser.parse_args(argv)
    paths = take(args.out)
    print(f"Wrote {len(paths)} images to {args.out}.")


if __name__ == "__main__":
    use_utf8_output()
    main()
