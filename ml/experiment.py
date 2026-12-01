"""Would you buy it? A small between-subjects experiment.

Each visitor sees ONE chart of the same stock, drawn in a randomly chosen mood (Honest, Investor
Day or Earnings Miss). The ticker is hidden ("This stock") so nobody answers from what they
already know about the company. They answer two questions on a 1 to 5 scale:

    buy        How likely would you be to buy this stock?      1 very unlikely ... 5 very likely
    perceived  Over the period shown, how did it do?           1 way down ... 5 way up

Then the page reveals which mood they saw. Answers go into a SQLite file (data/experiment.db),
and the results page compares Investor Day with Honest using a permutation test.
"""
import csv
import io
import random
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from ml.data import list_tickers

DB = Path(__file__).resolve().parent.parent / "data" / "experiment.db"
CONDITIONS = ["honest", "investor_day", "earnings_miss"]
PREFERRED_TICKER = "NVDA"  #used when it's downloaded; any ticker works


def experiment_ticker():
    tickers = list_tickers()
    if not tickers:
        return None
    return PREFERRED_TICKER if PREFERRED_TICKER in tickers else tickers[0]


def _connect():
    DB.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS answers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at TEXT NOT NULL,
        ticker TEXT NOT NULL,
        mood TEXT NOT NULL,
        buy INTEGER NOT NULL,
        perceived INTEGER NOT NULL,
        seconds REAL)""")
    return con


def pick_condition():
    #simple random assignment; with enough people the groups come out about the same size
    return random.choice(CONDITIONS)


def save_answer(ticker, mood, buy, perceived, seconds=None):
    if mood not in CONDITIONS:
        raise ValueError("unknown mood")
    buy, perceived = int(buy), int(perceived)
    if not (1 <= buy <= 5 and 1 <= perceived <= 5):
        raise ValueError("answers must be 1 to 5")
    with _connect() as con:
        #? placeholders let sqlite fill in the values safely
        con.execute("INSERT INTO answers (created_at, ticker, mood, buy, perceived, seconds) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (datetime.now(timezone.utc).isoformat(timespec="seconds"), ticker, mood,
                     buy, perceived, seconds))


def _rows():
    with _connect() as con:
        return con.execute("SELECT created_at, ticker, mood, buy, perceived, seconds "
                           "FROM answers ORDER BY id").fetchall()


def permutation_test(a, b, n=10000, seed=0):
    """Two-sided p-value for the difference in means, by shuffling the group labels.

    If the mood made no difference, the labels are arbitrary, so shuffling them should often
    produce a gap as big as the real one. The p-value is how often it does.
    """
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 2 or len(b) < 2:
        return None
    observed = a.mean() - b.mean()
    pooled = np.concatenate([a, b])
    rng = np.random.default_rng(seed)
    count = 0
    for _ in range(n):
        rng.shuffle(pooled)
        if abs(pooled[:len(a)].mean() - pooled[len(a):].mean()) >= abs(observed) - 1e-12:
            count += 1
    return round((count + 1) / (n + 1), 4)


def results():
    rows = _rows()
    groups = {m: {"buy": [], "perceived": []} for m in CONDITIONS}
    for _, _, mood, buy, perceived, _ in rows:
        if mood in groups:
            groups[mood]["buy"].append(buy)
            groups[mood]["perceived"].append(perceived)

    by_mood = []
    for m in CONDITIONS:
        b, p = groups[m]["buy"], groups[m]["perceived"]
        by_mood.append({
            "mood": m, "n": len(b),
            "buy_mean": round(float(np.mean(b)), 2) if b else None,
            "buy_share_4plus": round(sum(x >= 4 for x in b) / len(b), 3) if b else None,
            "perceived_mean": round(float(np.mean(p)), 2) if p else None,
            "buy_counts": [b.count(i) for i in range(1, 6)],
        })

    inv, hon = groups["investor_day"], groups["honest"]
    tests = {
        key: {"difference": (round(float(np.mean(inv[key]) - np.mean(hon[key])), 2)
                             if inv[key] and hon[key] else None),
              "p_value": permutation_test(inv[key], hon[key])}
        for key in ("buy", "perceived")
    }
    return {"total": len(rows), "by_mood": by_mood, "investor_vs_honest": tests}


def to_csv():
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["created_at", "ticker", "mood", "buy", "perceived", "seconds"])
    writer.writerows(_rows())
    return out.getvalue()
