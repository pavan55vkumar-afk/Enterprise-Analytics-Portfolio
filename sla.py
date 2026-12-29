"""The rules and sums behind the app. No Streamlit in here, so it is easy to test."""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).parent / "data" / "tickets.csv"
SNAPSHOT = pd.Timestamp("2026-06-01 09:00")
WARN_AT = 75  # percent of the target time used


def load(path=DATA, now=SNAPSHOT):
    df = pd.read_csv(path, parse_dates=["opened_at", "resolved_at"])
    df["open"] = df["resolved_at"].isna()
    end = df["resolved_at"].fillna(now)
    df["hours"] = (end - df["opened_at"]).dt.total_seconds() / 3600
    df["used_pct"] = df["hours"] / df["target_hours"] * 100
    df["late"] = df["used_pct"] > 100
    df["hours_left"] = df["target_hours"] - df["hours"]
    return df


def needs_attention(df, warn_at=WARN_AT):
    """Open tickets close to or past their target. Those that can still be saved come first."""
    risky = df[df["open"] & (df["used_pct"] >= warn_at)]
    return risky.sort_values(["late", "hours_left"], ascending=[True, True])


def by_category(df):
    done = df[~df["open"]]
    out = done.groupby("category").agg(
        tickets=("ticket_id", "count"), late=("late", "sum"), average_hours=("hours", "mean"),
        target_hours=("target_hours", "first"))
    out["late_pct"] = out["late"] / out["tickets"] * 100
    out["share_of_late_pct"] = out["late"] / out["late"].sum() * 100
    return out.sort_values("late", ascending=False).reset_index()


def compare_warnings(df, levels=(50, 75, 90)):
    """For each warning level: how many tickets it flags, and how many of those really ended up late."""
    done = df[~df["open"]]
    rows = []
    for level in levels:
        flagged = done[done["used_pct"] >= level]
        rows.append({"warn_at": level, "flagged": len(flagged),
                     "flagged_pct": len(flagged) / len(done) * 100,
                     "ended_late_pct": flagged["late"].mean() * 100})
    return pd.DataFrame(rows)


def summary(df):
    done = df[~df["open"]]
    return {
        "tickets": len(df), "resolved": len(done), "open": int(df["open"].sum()),
        "on_time_pct": (~done["late"]).mean() * 100,
        "rating_on_time": done.loc[~done["late"], "rating"].mean(),
        "rating_late": done.loc[done["late"], "rating"].mean(),
    }
