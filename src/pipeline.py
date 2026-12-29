"""Validate CSVs, create SQLite marts, export auditable tables and a browser BI snapshot."""
import argparse
import csv
import json
import re
import sqlite3
from datetime import date
from pathlib import Path

from src.generate_demo import SCHEMAS

ROOT = Path(__file__).resolve().parents[1]
MARTS = ("segment_kpis", "retention")
METRICS = ("signups", "eligible14", "kyc14", "activated14", "successful_txns", "failed_txns", "volume_paise")


class DataQualityError(ValueError):
    """Input or model failed its declared data contract."""


def iso(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise DataQualityError(f"Invalid ISO calendar date: {value!r}")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise DataQualityError(f"Invalid calendar date: {value!r}") from exc


def load_csv(conn, directory, table):
    """Read exact expected columns, normalize whitespace, reject malformed rows."""
    columns = SCHEMAS[table]
    with (directory / f"{table}.csv").open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if tuple(reader.fieldnames or ()) != columns:
            raise DataQualityError(f"{table}: expected columns {columns}; got {reader.fieldnames}")
        for line, row in enumerate(reader, 2):
            try:
                if None in row or any(v is None or not v.strip() for v in row.values()):
                    raise DataQualityError("missing or excess field")
                values = [row[c].strip() for c in columns]
                for i, name in enumerate(columns):
                    if name.endswith("_date"):
                        iso(values[i])
                    if name == "amount_paise":
                        if not re.fullmatch(r"[0-9]+", values[i]) or not 0 < int(values[i]) <= 10**10:
                            raise DataQualityError("amount_paise must be integer in [1, 10^10]")
                        values[i] = int(values[i])
                conn.execute(f"INSERT INTO {table} VALUES ({','.join('?' for _ in columns)})", values)
            except (DataQualityError, sqlite3.IntegrityError) as exc:
                raise DataQualityError(f"{table}.csv line {line}: {exc}") from exc


def validate(conn):
    checks = {
        "kyc_before_signup": "SELECT COUNT(*) FROM kyc k JOIN users u USING(user_id) WHERE approved_date<signup_date",
        "transaction_before_signup": "SELECT COUNT(*) FROM transactions t JOIN users u USING(user_id) WHERE transaction_date<signup_date",
        "success_without_prior_kyc": """SELECT COUNT(*) FROM transactions t LEFT JOIN kyc k USING(user_id)
            WHERE status='success' AND (approved_date IS NULL OR approved_date>transaction_date)""",
    }
    results = {name: conn.execute(sql).fetchone()[0] for name, sql in checks.items()}
    if any(results.values()):
        raise DataQualityError(f"Chronology violations: {results}")
    return results


def build(input_dir, start, cutoff):
    """Build into an isolated in-memory database; fail before publishing any marts."""
    if iso(start) >= iso(cutoff):
        raise DataQualityError("start must precede exclusive cutoff")
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    try:
        conn.executescript((ROOT / "sql/01_schema.sql").read_text())
        conn.execute("INSERT INTO config VALUES (?,?)", (start, cutoff))
        for table in SCHEMAS:
            load_csv(conn, Path(input_dir), table)
        quality = validate(conn)
        conn.executescript((ROOT / "sql/02_marts.sql").read_text())
        bad = conn.execute("""SELECT COUNT(*) FROM segment_kpis WHERE NOT
            (signups>=eligible14 AND eligible14>=kyc14 AND kyc14>=activated14)""").fetchone()[0]
        bad_r = conn.execute("SELECT COUNT(*) FROM retention WHERE active>eligible OR active<0").fetchone()[0]
        if bad or bad_r:
            raise DataQualityError("Funnel/retention invariant failed")
        quality.update(funnel_invariant=bad, retention_invariant=bad_r)
        return conn, quality
    except BaseException:
        conn.close()
        raise


def rows(conn, name):
    if name not in MARTS:
        raise ValueError("unknown mart")
    return [dict(r) for r in conn.execute(f"SELECT * FROM {name} ORDER BY 1,2,3" + (",4" if name=="retention" else ""))]


def snapshot(conn, quality, source):
    config = dict(conn.execute("SELECT * FROM config").fetchone())
    return {"metadata": {**config, "source": source, "quality_violations": quality,
                         "input_rows": {t: conn.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in SCHEMAS}},
            **{mart: rows(conn, mart) for mart in MARTS}}


def export(conn, payload, output, dashboard):
    output, dashboard = Path(output), Path(dashboard)
    output.mkdir(parents=True, exist_ok=True)
    dashboard.mkdir(parents=True, exist_ok=True)
    for mart in MARTS:
        columns = [c[0] for c in conn.execute(f"SELECT * FROM {mart} LIMIT 0").description]
        with (output / f"{mart}.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=columns)
            writer.writeheader()
            writer.writerows(payload[mart])
    (output / "quality_report.json").write_text(json.dumps(payload["metadata"], indent=2) + "\n", encoding="utf-8")
    # Escape angle brackets to avoid script injection when a snapshot is embedded in HTML.
    serialized = json.dumps(payload, ensure_ascii=True, separators=(",",":")).replace("<", "\\u003c")
    (dashboard / "data.js").write_text("window.BI_DATA = " + serialized + ";\n", encoding="utf-8")


def run(input_dir, output, dashboard, start, cutoff, source):
    conn, quality = build(input_dir, start, cutoff)
    try:
        payload = snapshot(conn, quality, source)
        export(conn, payload, output, dashboard)
        return payload
    finally:
        conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("data/raw"))
    parser.add_argument("--output", type=Path, default=Path("data/processed"))
    parser.add_argument("--dashboard", type=Path, default=Path("dashboard"))
    parser.add_argument("--start", default="2026-12-21")
    parser.add_argument("--cutoff", default="2027-03-22", help="exclusive date")
    parser.add_argument("--source", required=True, choices=["synthetic demo", "authorized cohort data"])
    args = parser.parse_args()
    try:
        data = run(args.input, args.output, args.dashboard, args.start, args.cutoff, args.source)
    except (DataQualityError, OSError) as exc:
        parser.exit(2, f"Data pipeline failed: {exc}\n")
    print(json.dumps(data["metadata"], indent=2))
