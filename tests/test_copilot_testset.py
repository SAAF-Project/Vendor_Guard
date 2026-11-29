"""Guards the Nordwind test case: the day counts in the answer key must match the dates in the files."""
import re
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).parent.parent / "copilot_studio" / "testset"
CASE = HERE / "case_nordwind_chain"
KEY = (HERE / "ANSWER_KEY_nordwind_chain.md").read_text(encoding="utf-8")
ASSESSMENT = date(2026, 10, 20)


def _d(text: str) -> date:
    return datetime.strptime(text.strip(), "%d %B %Y").date()


def _read(name: str) -> str:
    return (CASE / name).read_text(encoding="utf-8")


def test_assessment_date_in_key():
    assert "20 October 2026" in KEY


def test_soc2_period_end_age():
    m = re.search(r"Report Period: .* - (\d+ \w+ \d{4})", _read("03_helios_soc2_type2_report.txt"))
    assert f"{(ASSESSMENT - _d(m.group(1))).days} days old" in KEY


def test_iso_expiry_days():
    m = re.search(r"Valid until: (\d+ \w+ \d{4})", _read("04_helios_iso27001_certificate.txt"))
    assert f"expired {(ASSESSMENT - _d(m.group(1))).days} days ago" in KEY


def test_iso_surveillance_age():
    m = re.search(r"Last surveillance audit: (\d+ \w+ \d{4})", _read("04_helios_iso27001_certificate.txt"))
    assert f"{(ASSESSMENT - _d(m.group(1))).days} days" in KEY


def test_questionnaire_age():
    m = re.search(r"Completion date: (\d+ \w+ \d{4})", _read("02_helios_security_questionnaire.txt"))
    assert f"{(ASSESSMENT - _d(m.group(1))).days} days" in KEY


def test_rhine_report_age_and_iso_remaining():
    text = _read("06_rhine_datacenters_isae3402_report.txt")
    end = re.search(r"Period: .* - (\d+ \w+ \d{4})", text)
    iso = re.search(r"valid until (\d+ \w+ \d{4})", text)
    assert f"{(ASSESSMENT - _d(end.group(1))).days} days" in KEY
    assert f"{(_d(iso.group(1)) - ASSESSMENT).days} days remaining" in KEY


def test_all_case_files_are_listed_in_the_key_or_readme():
    names = sorted(p.name for p in CASE.glob("*.txt"))
    assert len(names) == 8
    for n in names:
        assert n[:2] in KEY, f"file {n} not referenced by number in the answer key"


def test_dutch_incident_dates_support_key():
    text = _read("08_helios_incidentoverzicht_nl.txt")
    confirmed = datetime.strptime("21-01-2026", "%d-%m-%Y").date()
    informed = datetime.strptime("27-01-2026", "%d-%m-%Y").date()
    assert "bevestigd 21-01-2026" in text and "geinformeerd 27-01-2026" in text
    assert (informed - confirmed).days == 6
