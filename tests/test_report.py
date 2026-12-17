import json
from datetime import UTC, datetime

from sentinelit_triage.cli import main
from sentinelit_triage.model import Finding, rank
from sentinelit_triage.report import render_html

NOW = datetime(2026, 12, 12, 18, 0, tzinfo=UTC)


def _ranked():
    return rank(
        [
            Finding("CVE-2021-44228", cvss=10.0, in_kev=True, asset="web-01"),
            Finding("CVE-2099-0002", cvss=6.5, asset="app-02"),
            Finding("CVE-2099-0004", asset="printer"),
        ]
    )


def test_report_is_complete_html_with_counts_and_timestamp():
    html = render_html(_ranked(), generated_at=NOW)
    assert html.startswith("<!doctype html>")
    assert "2026-12-12 18:00 UTC" in html
    assert "3 findings" in html
    assert "CVE-2021-44228" in html
    assert "fix today (actively exploited)" in html
    assert 'class="tile"><b style="color:var(--p0)">1</b>' in html


def test_report_escapes_untrusted_input():
    evil = '<script>alert(1)</script>"&'
    html = render_html(
        rank([Finding("CVE-2099-0001", cvss=5.0, asset=evil)]),
        title=evil,
        source_note=evil,
        generated_at=NOW,
    )
    assert "<script>alert(1)" not in html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html


def test_report_has_no_scripts_or_external_requests():
    html = render_html(_ranked(), generated_at=NOW)
    assert "<script" not in html
    assert "src=" not in html


def test_empty_report_still_renders():
    html = render_html([], generated_at=NOW)
    assert "0 findings" in html


def test_cli_writes_html_file(tmp_path, capsys):
    findings = tmp_path / "f.json"
    findings.write_text(json.dumps([{"cve": "CVE-2021-44228", "cvss": 10.0, "asset": "web-01"}]))
    out = tmp_path / "report.html"
    rc = main([str(findings), "--html", str(out), "--title", "Demo", "--note", "sample data"])
    assert rc == 0
    text = out.read_text(encoding="utf-8")
    assert "<title>Demo</title>" in text
    assert "sample data" in text
    assert "CVE-2021-44228" in capsys.readouterr().out


def test_dark_theme_and_back_link():
    html = render_html(_ranked(), generated_at=NOW, theme="dark", back_href="/", back_label="Home <b>")
    assert "color-scheme:dark" in html
    assert '<a class="back" href="/">&larr; Home &lt;b&gt;</a>' in html


def test_default_report_has_no_back_link_and_follows_reader_theme():
    html = render_html(_ranked(), generated_at=NOW)
    assert 'class="back"' not in html
    assert "color-scheme:light dark" in html


def test_cli_theme_and_back_link(tmp_path):
    findings = tmp_path / "f.json"
    findings.write_text(json.dumps([{"cve": "CVE-2021-44228", "cvss": 10.0, "asset": "web-01"}]))
    out = tmp_path / "r.html"
    args = ["--html", str(out), "--theme", "dark", "--back-link", "/", "--back-label", "James Zulu"]
    rc = main([str(findings), *args])
    assert rc == 0
    text = out.read_text(encoding="utf-8")
    assert "color-scheme:dark" in text and "&larr; James Zulu" in text
