from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import analysis
import prepare

ROOT = Path(__file__).parent.parent
COLUMNS = ("number,sys_mod_count,opened_at,sys_updated_at,category,subcategory,u_symptom,priority,"
           "assignment_group,reassignment_count,made_sla,incident_state,resolved_at,closed_at")


def test_log_becomes_one_row_per_ticket(tmp_path):
    raw = tmp_path / "log.csv"
    raw.write_text("\n".join([
        COLUMNS,
        "A,2,1/3/2016 09:00,1/3/2016 12:00,Type 2,Sub 1,?,3,Team 2,1,false,Closed,1/3/2016 12:00,6/3/2016 12:00",   # out of order on purpose
        "A,0,1/3/2016 09:00,1/3/2016 09:00,Type 1,Sub 1,?,3,Team 1,0,true,New,1/3/2016 12:00,6/3/2016 12:00",
        "A,1,1/3/2016 09:00,1/3/2016 11:30,Type 1,Sub 1,?,3,Team 2,1,true,Awaiting User Info,1/3/2016 12:00,6/3/2016 12:00",
        "B,0,2/3/2016 09:00,2/3/2016 09:00,Type 1,?,Symptom 1,3,?,0,true,Closed,?,2/3/2016 11:00"]))
    lines = prepare.build(raw, tmp_path / "out.csv").read_text().splitlines()
    assert lines[1] == "A,2016-03-01 09:00:00,Type 1,Sub 1,Unknown,3,Team 1,Team 2,1,true,2.5,3.0,0.5"
    assert lines[2] == "B,2016-03-02 09:00:00,Type 1,Unknown,Symptom 1,3,,,0,false,,2.0,"


def test_numbers_quoted_in_the_readme():
    handoffs = analysis.query("2_handoffs")
    assert handoffs["tickets"].sum() == 24_918
    assert handoffs["late_pct"].round().tolist() == [22, 43, 60, 67, 75, 86]
    fair = analysis.query("3_fair_comparison").iloc[0]
    assert (round(fair["late_pct_kept"]), round(fair["late_pct_passed_on"])) == (35, 54)
    assert round(analysis.query("4_where_it_starts").iloc[0]["share_of_handoffs_pct"]) == 48
    routing = analysis.query("5_routing_test").iloc[0]
    assert (routing["needed_another_team"], routing["moved_correctly"]) == (864, 129)


def test_numbers_quoted_in_the_proposal():
    text = (ROOT / "docs" / "business-analysis.md").read_text()
    f = analysis.query("8_process_facts").iloc[0]
    assert (round(f["no_symptom_pct"]), round(f["passed_on_pct"]), round(f["passed_on_twice_pct"])) == (22, 46, 21)
    assert (round(f["waited_for_user_pct"]), round(f["waiting_share_of_time_pct"]), round(f["late_pct_passed_on_twice"])) == (22, 28, 68)
    assert round(f["usual_hours_waiting"] / 24) == 4
    groups = analysis.query("6_waiting_for_user")
    assert groups["late_pct"].round().tolist() == [15, 62, 45, 75] and groups["tickets"].iloc[3] == 3_670
    fair = analysis.query("7_waiting_fair_comparison").iloc[0]
    assert (round(fair["late_pct_did_not_wait"]), round(fair["late_pct_waited"])) == (37, 70)
    routing = analysis.query("5_routing_test").iloc[0]
    assert routing["moved_by_rule"] - routing["moved_correctly"] == 68
    for row in analysis.query("9_benefits").itertuples():
        cells = [f"about {n:,} ({n / row.late_now:.0%})" for n in (row.fewer_late_if_handoffs_avoided, row.fewer_late_if_waits_avoided)]
        assert f"| {row.avoided_pct}% | {cells[0]} | {cells[1]} |" in text
    assert "9,115 of 24,918" in text and row.late_now == 9_115


@pytest.mark.parametrize("entry", ["app.py", "project_2_operations_rca/app.py"])
def test_app_opens_and_the_slider_works(entry):
    app = AppTest.from_file(str(ROOT / entry), default_timeout=30).run()
    assert not app.exception
    before = [m.value for m in app.markdown if "fewer late tickets" in m.value]
    app = app.slider[0].set_value(50).run()
    after = [m.value for m in app.markdown if "fewer late tickets" in m.value]
    assert not app.exception and before != after
