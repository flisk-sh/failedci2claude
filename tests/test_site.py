"""backtogreen.flisk.si is one static page (docs/index.html, served by GitHub Pages): it must use Flisk Sans."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"
PAGE = (DOCS / "index.html").read_text(encoding="utf-8")
FONT_LINK = '<link rel="stylesheet" href="https://flisk.si/assets/fonts/flisk-sans.css?v=1">'


class Site(unittest.TestCase):
    def test_page_links_the_shared_flisk_sans_stylesheet_before_its_own_style(self):
        assert PAGE.count(FONT_LINK) == 1
        assert PAGE.index(FONT_LINK) < PAGE.index("<style>")

    def test_title_names_flisk(self):
        assert re.search(r"<title>[^<]*Flisk", PAGE)

    def test_text_stack_starts_with_flisk_sans(self):
        assert re.search(r'--sans:"Flisk Sans",', PAGE)
        assert "--sans:system-ui" not in PAGE

    def test_headlines_use_weight_450_and_tight_spacing(self):
        for tag in ("h1", "h2"):
            rule = re.search(r"^" + tag + r"\{[^}]*\}", PAGE, re.M).group(0)
            assert "font-family:var(--sans)" in rule
            assert "font-weight:450" in rule
            assert "letter-spacing:-.016em" in rule

    def test_no_old_font_hosts_and_no_font_files_in_the_repo(self):
        assert "fonts.googleapis.com" not in PAGE and "fonts.gstatic.com" not in PAGE
        assert not list(DOCS.rglob("*.woff2")) and not list(DOCS.rglob("*.woff")) and not list(DOCS.rglob("*.ttf"))

    def test_page_loads_no_font_script_and_sets_no_stricter_csp(self):
        # GitHub Pages sends no CSP header; if a meta CSP is ever added it must allow flisk.si styles and GitHub fonts.
        assert "FontFace(" not in PAGE
        meta = re.search(r'<meta http-equiv="Content-Security-Policy" content="([^"]*)"', PAGE)
        if meta:
            csp = meta.group(1)
            assert "https://flisk.si" in re.search(r"style-src[^;]*", csp).group(0)
            assert "https://raw.githubusercontent.com" in re.search(r"font-src[^;]*", csp).group(0)

    def test_footer_tells_visitors_github_gets_their_ip_for_the_font(self):
        assert "Flisk Sans loads from GitHub (raw.githubusercontent.com, stylesheet from flisk.si)" in PAGE


    def test_page_loads_the_shared_flisk_header_once(self):
        assert PAGE.count('<script src="https://flisk.si/assets/bar.js" defer></script>') == 1
