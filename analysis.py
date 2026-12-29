"""Run the SQL files on the ticket data."""
from pathlib import Path

import duckdb

ROOT = Path(__file__).parent


def query(name):
    con = duckdb.connect()
    con.read_csv(str(ROOT / "data" / "tickets.csv")).create("tickets")
    return con.sql(sql(name)).df()


def sql(name):
    return (ROOT / "sql" / f"{name}.sql").read_text()


if __name__ == "__main__":
    for name in ("2_handoffs", "3_fair_comparison", "4_where_it_starts", "5_routing_test"):
        print(f"\n{name}\n{query(name).head(6).to_string(index=False)}")
