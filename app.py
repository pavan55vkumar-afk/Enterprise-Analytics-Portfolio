"""Support ticket monitor. Run with: streamlit run app.py"""
import altair as alt
import streamlit as st

import replies
import sla

BLUE, RED = "#2457a6", "#c2410c"

st.set_page_config(page_title="Support ticket monitor", layout="wide")


@st.cache_data
def tickets():
    return sla.load()


def left(hours):
    return f"{hours:.0f}h left" if hours >= 0 else f"{-hours:.0f}h late"


def queue_page(df):
    warn_at = st.slider("Warn me when this much of the target time is used", 50, 95, sla.WARN_AT, 5, format="%d%%")
    risky = sla.needs_attention(df, warn_at)
    late = int(risky["late"].sum())
    a, b, c = st.columns(3)
    a.metric("Open tickets", int(df["open"].sum()))
    b.metric("Can still be saved", len(risky) - late)
    c.metric("Already late", late)
    if risky.empty:
        st.success("Nothing needs attention at this warning level.")
        return

    table = risky.assign(time=risky["hours_left"].map(left))
    st.dataframe(
        table[["ticket_id", "category", "priority", "used_pct", "time"]], hide_index=True,
        column_config={
            "ticket_id": "Ticket", "category": "Type", "priority": "Priority", "time": "Time",
            "used_pct": st.column_config.NumberColumn("Target time used", format="%.0f%%")})

    ticket = risky.set_index("ticket_id").loc[st.selectbox("Write to the customer about", risky["ticket_id"])]
    ai = replies.ai_available()
    if ai and st.button("Draft with AI"):
        try:
            st.session_state[f"draft_{ticket.name}"] = replies.ai_draft(ticket)
        except Exception:
            st.warning("The AI draft didn't work, so here is the standard reply instead.")
    key = f"draft_{ticket.name}"
    st.session_state.setdefault(key, replies.standard(ticket))
    st.text_area("Reply", key=key, height=190)
    st.caption("Nothing is sent from here. Check the reply, then copy it into your help desk."
               + ("" if ai else " AI drafts are switched off because no Gemini key is set."))


def reasons_page(df):
    total, cats = sla.summary(df), sla.by_category(df)
    worst = cats.iloc[0]
    st.subheader(f"{worst['category']}s make up {worst['share_of_late_pct']:.0f}% of late tickets")
    st.write(f"They are only {worst['tickets'] / total['resolved']:.0%} of resolved tickets. "
             f"They take {worst['average_hours']:.0f} hours on average against a target of {worst['target_hours']:.0f}, "
             "so even a small delay makes them late.")
    st.altair_chart(alt.Chart(cats).mark_bar().encode(
        x=alt.X("late:Q", title="Late tickets"),
        y=alt.Y("category:N", sort="-x", title=None),
        color=alt.condition(alt.datum.category == worst["category"], alt.value(RED), alt.value(BLUE)),
        tooltip=["category", "tickets", "late"]).properties(height=190))
    a, b, c = st.columns(3)
    a.metric("Resolved on time", f"{total['on_time_pct']:.0f}%")
    b.metric("Rating when on time", f"{total['rating_on_time']:.1f} / 5")
    c.metric("Rating when late", f"{total['rating_late']:.1f} / 5")

    st.subheader("When should the warning go off?")
    st.write("An early warning gives more time but flags more tickets that would have been fine.")
    st.dataframe(sla.compare_warnings(df), hide_index=True, column_config={
        "warn_at": st.column_config.NumberColumn("Warn at", format="%d%%"), "flagged": "Tickets flagged",
        "flagged_pct": st.column_config.NumberColumn("Share of all tickets", format="%.0f%%"),
        "ended_late_pct": st.column_config.NumberColumn("Of those, ended up late", format="%.0f%%")})


st.title("Support ticket monitor")
st.caption(f"Sample data, shown as it stood on {sla.SNAPSHOT:%-d %B %Y at %H:%M}")
queue, reasons = st.tabs(["Needs attention", "Why tickets run late"])
with queue:
    queue_page(tickets())
with reasons:
    reasons_page(tickets())
