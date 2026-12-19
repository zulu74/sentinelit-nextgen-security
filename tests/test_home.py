import re
from pathlib import Path

HOME_DIR = Path(__file__).resolve().parent.parent / "home"
REPOS = [
    "sentinelit-nextgen-security",
    "secure-ingest-vault",
    "secure-cloud-landing-zone",
    "breach-replay-aws",
    "nexus-workspace",
]


def _html() -> str:
    return (HOME_DIR / "index.html").read_text(encoding="utf-8")


def test_home_page_is_complete_and_titled():
    html = _html()
    assert html.startswith("<!doctype html>")
    assert "<title>James Zulu" in html
    assert 'href="/report/"' in html


def test_home_page_links_every_public_project():
    html = _html()
    for repo in REPOS:
        assert f"https://github.com/zulu74/{repo}" in html


def test_home_page_has_a_strict_content_security_policy():
    html = _html()
    m = re.search(r'http-equiv="Content-Security-Policy" content="([^"]+)"', html)
    assert m, "missing CSP meta tag"
    csp = m.group(1)
    assert "default-src 'none'" in csp
    assert "script-src 'self'" in csp
    assert "unsafe-inline" not in csp
    assert "unsafe-eval" not in csp


def test_home_page_has_no_inline_code_and_no_external_assets():
    html = _html()
    assert not re.search(r"<script(?![^>]*\ssrc=)[^>]*>", html, re.I), "inline script"
    assert "<style" not in html.lower(), "inline style block"
    assert not re.search(r'\sstyle="', html, re.I), "inline style attribute"
    assert not re.search(r"\son[a-z]+=", html, re.I), "inline event handler"
    assert not re.search(r'<(?:link|script|img|iframe)[^>]+(?:href|src)="(?:https?:)?//', html, re.I)


def test_assets_exist_and_make_no_network_requests():
    for name in ("style.css", "space.js"):
        assert (HOME_DIR / name).is_file()
    css = (HOME_DIR / "style.css").read_text(encoding="utf-8")
    js = (HOME_DIR / "space.js").read_text(encoding="utf-8")
    assert "@import" not in css
    assert not re.search(r"url\(\s*['\"]?(?:https?:)?//", css)
    banned = ("fetch(", "XMLHttpRequest", "WebSocket", "sendBeacon", "eval(", "new Function",
              "document.write", "innerHTML")
    for word in banned:
        assert word not in js, word


def test_home_page_respects_reduced_motion():
    assert "prefers-reduced-motion" in (HOME_DIR / "style.css").read_text(encoding="utf-8")
    assert "prefers-reduced-motion" in (HOME_DIR / "space.js").read_text(encoding="utf-8")


def test_home_page_does_not_mention_private_work():
    for f in HOME_DIR.iterdir():
        assert "appsec-orchestrator" not in f.read_text(encoding="utf-8")


def test_home_page_links_linkedin_without_tracking_parameters():
    html = _html()
    assert html.count("https://www.linkedin.com/in/james-zulu-43153a1b6\"") == 2
    assert "utm_" not in html
