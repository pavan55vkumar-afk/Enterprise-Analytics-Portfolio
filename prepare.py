"""Rebuild data/tickets.csv from the original log. Only needed if you change sql/1_tickets.sql."""
import io
import tempfile
import urllib.request
import zipfile
from pathlib import Path

import duckdb

URL = "https://archive.ics.uci.edu/static/public/498/incident+management+process+enriched+event+log.zip"
ROOT = Path(__file__).parent


def build(raw_csv, out=ROOT / "data" / "tickets.csv"):
    con = duckdb.connect()
    con.execute("SET VARIABLE raw_file = ?", [str(raw_csv)])
    tickets = con.sql((ROOT / "sql" / "1_tickets.sql").read_text())
    tickets.write_csv(str(out))
    return out


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder, urllib.request.urlopen(URL, timeout=120) as reply:
        archive = zipfile.ZipFile(io.BytesIO(reply.read()))
        print("Saved", build(archive.extract("incident_event_log.csv", folder)))
