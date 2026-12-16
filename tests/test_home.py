import re
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent / "home" / "index.html"
REPOS = [
    "sentinelit-nextgen-security",
    "secure-ingest-vault",
    "secure-cloud-landing-zone",
    "breach-replay-aws",
    "nexus-workspace",
]


def _html() -> str:
    return HOME.read_text(encoding="utf-8")


def test_home_page_is_complete_and_titled():
    html = _html()
    assert html.startswith("<!doctype html>")
    assert "<title>James Zulu" in html
    assert 'href="/report/"' in html


def test_home_page_links_every_public_project():
    html = _html()
    for repo in REPOS:
        assert f"https://github.com/zulu74/{repo}" in html


def test_home_page_has_no_scripts_and_no_external_assets():
    html = _html()
    assert "<script" not in html.lower()
    assert not re.search(r'<(?:link|img|iframe)[^>]+(?:href|src)="https?://', html)
    assert "@import" not in html


def test_home_page_does_not_mention_private_work():
    assert "appsec-orchestrator" not in _html()
