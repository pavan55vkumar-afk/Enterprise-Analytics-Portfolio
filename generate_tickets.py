"""Create the sample support tickets in data/tickets.csv.

No real customers are involved. The patterns are planted on purpose: delivery
issues take longest, and customers score late tickets lower.
"""
from pathlib import Path

import numpy as np
import pandas as pd

START = pd.Timestamp("2026-05-11 00:00")
SNAPSHOT = pd.Timestamp("2026-06-01 09:00")  # "now" in the app, so the figures stay the same
TICKETS = 1000

# category: (share of tickets, target hours, typical hours to resolve, usual rating)
CATEGORIES = {
    "Billing": (0.30, 24, 12, 4.2),
    "Technical support": (0.28, 48, 34, 3.9),
    "Account access": (0.22, 12, 6, 4.5),
    "Delivery issue": (0.20, 72, 66, 3.8),
}
SPEED = {"High": 0.6, "Medium": 1.0, "Low": 1.25}


def make_tickets(seed=7):
    rng = np.random.default_rng(seed)
    names = list(CATEGORIES)
    category = rng.choice(names, TICKETS, p=[CATEGORIES[n][0] for n in names])
    priority = rng.choice(list(SPEED), TICKETS, p=[0.2, 0.5, 0.3])
    minutes = np.sort(rng.integers(0, int((SNAPSHOT - START).total_seconds() // 60), TICKETS))

    rows = []
    for i in range(TICKETS):
        _, target, typical, rating = CATEGORIES[category[i]]
        opened = START + pd.Timedelta(minutes=int(minutes[i]))
        hours = max(0.5, rng.gamma(6, typical * SPEED[priority[i]] / 6))
        resolved = opened + pd.Timedelta(hours=hours)
        done = resolved <= SNAPSHOT
        score = rating + rng.normal(0, 0.6) - (1.6 if hours > target else 0)
        rows.append({
            "ticket_id": f"T{i + 1:04d}",
            "opened_at": opened,
            "resolved_at": resolved.round("min") if done else pd.NaT,
            "category": category[i],
            "priority": priority[i],
            "target_hours": target,
            "rating": int(np.clip(round(score), 1, 5)) if done else pd.NA,
        })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    out = Path(__file__).parent / "data" / "tickets.csv"
    out.parent.mkdir(exist_ok=True)
    make_tickets().to_csv(out, index=False)
    print(f"Saved {out}")
