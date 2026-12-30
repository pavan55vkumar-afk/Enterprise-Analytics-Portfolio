"""Why are support tickets late? Run with: streamlit run app.py"""
import altair as alt
import streamlit as st

import analysis

INK, GREY, ORANGE = "#1F2A37", "#B9BEC6", "#C8501E"

REPO = "https://github.com/pavan55vkumar-afk/Enterprise-Analytics-Portfolio"

st.set_page_config(page_title="Why are support tickets late?", layout="centered")


@st.cache_data
def query(name):
    return analysis.query(name)


def bars(df, x, y, title, colour, height=280):
    df["label"] = df[y].round().astype(int).astype(str) + "%"
    top = float(df[y].max()) * 1.15
    base = alt.Chart(df).encode(
        x=alt.X(f"{x}:N", sort=None, title=title, scale=alt.Scale(paddingInner=0.4, paddingOuter=0.3), axis=alt.Axis(labelAngle=0, labelLimit=200, labelFontSize=13, titleFontSize=13)),
        y=alt.Y(f"{y}:Q", axis=None, scale=alt.Scale(domain=[0, top])))
    text = base.mark_text(dy=-10, fontSize=16, fontWeight="bold", color=INK).encode(text="label:N")
    st.altair_chart((base.mark_bar().encode(color=colour) + text).properties(height=height))


def show_sql(name):
    with st.expander("See the SQL"):
        st.code(analysis.sql(name), language="sql")


handoffs = query("2_handoffs")
fair = query("3_fair_comparison").iloc[0]
teams = query("4_where_it_starts")
routing = query("5_routing_test").iloc[0]

total = int(handoffs["tickets"].sum())
passed_on = int(handoffs.loc[handoffs["handoffs"] > 0, "tickets"].sum())
late = round((handoffs["tickets"] * handoffs["late_pct"]).sum() / 100)
waiting = query("6_waiting_for_user")
waiting_fair = query("7_waiting_fair_comparison").iloc[0]
facts = query("8_process_facts").iloc[0]
gap = fair["late_pct_passed_on"] - fair["late_pct_kept"]
busiest = teams.iloc[0]

st.title("Why are support tickets late?")
st.markdown(f"I looked at **{total:,} real IT support tickets** from one company. More than a third missed their deadline. "
            "One pattern stood out: tickets that get passed around are the ones that run late.")

st.header("1. Each time a ticket is passed on, it's more likely to be late")
chart = handoffs.copy()
chart["times"] = chart["handoffs"].astype(str).replace({"0": "Never", "5": "5 or more"})
bars(chart, "times", "late_pct", "Times passed to another person or team",
     alt.condition(alt.datum.times == "Never", alt.value(GREY), alt.value(ORANGE)))
st.caption("Share of tickets that missed their deadline")
show_sql("2_handoffs")

st.header("2. It isn't only because those tickets are harder")
st.markdown("Hard tickets get passed on more, so that comparison isn't quite fair. "
            "I compared them again, this time only with tickets of the same type, priority and month.")
pair = fair[["late_pct_kept", "late_pct_passed_on"]].rename("late_pct").reset_index(drop=True).to_frame().astype(float)
pair["group"] = ["Kept by one person", "Passed on"]
bars(pair, "group", "late_pct", "Similar tickets, share that were late",
     alt.condition(alt.datum.group == "Passed on", alt.value(ORANGE), alt.value(GREY)), height=230)
st.markdown(f"The gap gets smaller, but it's still **{gap:.0f} points**.")
show_sql("3_fair_comparison")

st.header("3. Almost half of it starts with one team")
a, b, c = st.columns(3)
a.metric("Of passed-on tickets", f"{busiest['share_of_handoffs_pct']:.0f}%", help=f"The data calls this team {busiest['team']}")
b.metric("Usual wait before passing on", f"About {round(busiest['usual_hours_before_first_handoff'] * 60, -1):.0f} min")
c.metric("Tickets they take first", f"{busiest['tickets'] / total:.0%}")
st.markdown("This team takes about half of all new tickets. When it passes one on, it usually does so within the hour. "
            "So this looks like a sorting problem at the start, not people getting stuck.")
show_sql("4_where_it_starts")

st.header("4. Waiting for the user goes with lateness too")
st.markdown(f"**{facts['waited_for_user_pct']:.0f}% of tickets** stopped because the team needed more from the user, "
            f"and half of those waits lasted about {facts['usual_hours_waiting'] / 24:.0f} days or more. Tickets with both problems did worst.")
both = waiting[["late_pct"]].copy()
both["group"] = ["Neither", "Waited for user", "Passed on", "Both"]
bars(both, "group", "late_pct", "Share of tickets that were late",
     alt.condition(alt.datum.group == "Neither", alt.value(GREY), alt.value(ORANGE)), height=230)
st.markdown(f"Among similar tickets, {waiting_fair['late_pct_waited']:.0f}% were late if they waited for the user "
            f"and {waiting_fair['late_pct_did_not_wait']:.0f}% if they didn't.")
show_sql("6_waiting_for_user")

st.header("5. The obvious fix doesn't work")
st.markdown("My first idea was to send each type of ticket straight to the team that usually ends up with it. "
            "I worked out the rules from March and April, then tried them on May.")
a, b = st.columns(2)
a.metric("Tickets that needed another team", f"{routing['needed_another_team']:,.0f}")
b.metric("Sent to the right team by the rules", f"{routing['moved_correctly']:,.0f}")
st.markdown(f"The rules also moved {routing['moved_by_rule'] - routing['moved_correctly']:.0f} tickets to the wrong place. "
            "The ticket type alone doesn't say enough about where the ticket should go.")
show_sql("5_routing_test")

st.header("6. What I'd do instead")
st.markdown("""
1. **Ask three clear questions** when a ticket is logged, so the first team knows where it belongs.
2. **Give each ticket one owner** who stays responsible for the deadline, even when another team is helping.
3. **Chase missing details quickly:** one full request to the user, a reminder the next working day, then a call.
4. **Try it with one team for four weeks** and compare the late tickets before and after.
""")
st.image(str(analysis.ROOT / "docs" / "process-proposed.svg"), caption="The proposed workflow. Orange boxes are the changes.")
st.markdown(f"**[Read the full proposal]({REPO}/blob/main/docs/business-analysis.md)** for the process map, business requirements, "
            "options compared and expected benefits.")
share = st.slider("If this stopped some tickets being passed on:", 5, 50, 25, 5, format="%d%%")
saved = passed_on * share / 100 * gap / 100
st.markdown(f"#### About {round(saved, -1):,.0f} fewer late tickets, or {saved / late:.0%} of the total")
st.caption("A rough upper estimate. It assumes passing a ticket on is what makes it late, which this data can't prove. That's why I'd run a trial.")

st.divider()
st.caption("Data: Amaral, Fantinato and Peres (2018), [Incident management process enriched event log](https://doi.org/10.24432/C57S4H), "
           "UCI Machine Learning Repository, CC BY 4.0. Names of teams and people were removed by the authors. "
           f"[Code and notes on GitHub]({REPO}). The tickets are real. The new workflow is a proposal and hasn't been put into practice. "
           "Built with help from an AI assistant.")
