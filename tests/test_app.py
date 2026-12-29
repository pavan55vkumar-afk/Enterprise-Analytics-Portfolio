from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

import generate_tickets
import replies
import sla

ROOT = Path(__file__).parent.parent


def ticket_file(tmp_path, rows):
    path = tmp_path / "t.csv"
    pd.DataFrame(rows, columns=["ticket_id", "opened_at", "resolved_at", "category", "priority", "target_hours",
                                "rating"]).to_csv(path, index=False)
    return path


def test_queue_puts_tickets_that_can_be_saved_first(tmp_path):
    path = ticket_file(tmp_path, [
        ["late", "2026-05-31 09:00", None, "Billing", "Low", 12, None],
        ["close", "2026-05-31 09:00", None, "Billing", "Low", 30, None],
        ["fine", "2026-06-01 08:00", None, "Billing", "Low", 24, None],
        ["closed", "2026-05-20 09:00", "2026-05-25 09:00", "Billing", "Low", 24, 2]])
    assert list(sla.needs_attention(sla.load(path))["ticket_id"]) == ["close", "late"]


def test_exactly_on_target_is_not_late(tmp_path):
    path = ticket_file(tmp_path, [["a", "2026-05-20 09:00", "2026-05-21 09:00", "Billing", "Low", 24, 5]])
    assert not sla.load(path)["late"].iloc[0]


def test_every_late_ticket_was_flagged_first():
    df = sla.load()
    done = df[~df["open"]]
    for _, row in sla.compare_warnings(df).iterrows():
        assert round(row["flagged"] * row["ended_late_pct"] / 100) == done["late"].sum()


def test_saved_data_matches_the_generator(tmp_path):
    generate_tickets.make_tickets().to_csv(tmp_path / "t.csv", index=False)
    assert (tmp_path / "t.csv").read_text() == sla.DATA.read_text()


@pytest.mark.parametrize("entry", ["app.py", "project_2_operations_rca/app.py"])
def test_app_opens_without_a_key(entry, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    app = AppTest.from_file(str(ROOT / entry), default_timeout=30).run()
    assert not app.exception
    assert app.title[0].value == "Support ticket monitor"
    assert app.text_area[0].value.startswith("Hi,")


def test_ai_draft_fills_the_reply_and_failure_keeps_the_standard_one(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test")
    monkeypatch.setattr(replies, "ai_draft", lambda ticket: "Drafted")
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    assert app.button[0].click().run().text_area[0].value == "Drafted"

    def broken(ticket):
        raise RuntimeError
    monkeypatch.setattr(replies, "ai_draft", broken)
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    app = app.button[0].click().run()
    assert app.warning and app.text_area[0].value.startswith("Hi,")
