import json

import pytest

from sentinelit_triage import Finding, Priority, load_epss_csv, load_kev_json, prioritise, rank
from sentinelit_triage.cli import build_findings, main


@pytest.mark.parametrize(
    "kw,expected",
    [
        (dict(in_kev=True, cvss=2.0, epss=0.0), Priority.P0),
        (dict(epss=0.70, cvss=3.0), Priority.P1),
        (dict(epss=0.699, cvss=9.8), Priority.P2),           # just under the P1 EPSS cut-off
        (dict(cvss=9.0, epss=0.30), Priority.P2),
        (dict(cvss=8.9, epss=0.30), Priority.P3),
        (dict(cvss=7.0, epss=0.10), Priority.P3),
        (dict(cvss=7.0, epss=0.0999), Priority.P4),
        (dict(cvss=9.8), Priority.P4),                       # no EPSS data: severity only
        (dict(cvss=6.9, epss=0.2), Priority.P5),
        (dict(cvss=0.0), Priority.P6),
        (dict(), Priority.P6),
    ],
)
def test_thresholds(kw, expected):
    assert prioritise(Finding("CVE-X", **kw)) == expected


def test_high_cvss_low_epss_ranks_below_mid_cvss_high_epss():
    a = Finding("CVE-A", cvss=9.8, epss=0.001)
    b = Finding("CVE-B", cvss=6.5, epss=0.94)
    assert prioritise(a) > prioritise(b)
    assert [f.cve for f, _ in rank([a, b])] == ["CVE-B", "CVE-A"]


def test_kev_beats_everything():
    assert prioritise(Finding("CVE-X", cvss=0.0, epss=0.0, in_kev=True)) == Priority.P0


@pytest.mark.parametrize("bad", [-1, 11, "abc", float("nan")])
def test_out_of_range_scores_count_as_missing(bad):
    assert prioritise(Finding("CVE-X", cvss=bad)) == Priority.P6
    assert prioritise(Finding("CVE-X", epss=bad, cvss=9.8)) == Priority.P4


def test_risk_scores_are_monotonic():
    scores = [p.risk_score for p in Priority]
    assert scores == sorted(scores, reverse=True)


def test_feeds_and_cli(tmp_path, capsys):
    kev = tmp_path / "kev.json"
    kev.write_text(json.dumps({"vulnerabilities": [{"cveID": "cve-2021-44228"}, {"x": 1}]}))
    epss = tmp_path / "epss.csv"
    epss.write_text("#model_version:v,score_date:d\ncve,epss,percentile\nCVE-2099-0002,0.94,0.9\nbad,notanumber,0\n")
    assert load_kev_json(kev) == {"CVE-2021-44228"}
    assert load_epss_csv(epss) == {"CVE-2099-0002": 0.94}

    findings = tmp_path / "f.json"
    findings.write_text(json.dumps([{"cve": "CVE-2021-44228"}, {"cve": "CVE-2099-0002", "cvss": 6.5}]))
    built = build_findings(json.loads(findings.read_text()), load_kev_json(kev), load_epss_csv(epss))
    assert built[0].in_kev and built[1].epss == 0.94

    assert main([str(findings), "--kev", str(kev), "--epss", str(epss), "--json"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert [r["priority"] for r in out] == ["P0", "P1"]


def test_text_output_and_example_files(capsys):
    assert main(["examples/findings.json", "--kev", "examples/kev_sample.json",
                 "--epss", "examples/epss_sample.csv"]) == 0
    text = capsys.readouterr().out
    lines = [ln.split()[0] for ln in text.strip().splitlines()[1:]]
    assert lines == ["P0", "P1", "P3", "P4", "P6"]
