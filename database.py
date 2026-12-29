"""Saves every ticket and decision to a SQLite database."""

import sqlite3
from contextlib import closing

FILE = "tickets.db"


def connect(file=FILE):
    db = sqlite3.connect(file)
    db.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY,
            created TEXT DEFAULT CURRENT_TIMESTAMP,
            ticket TEXT NOT NULL,
            category TEXT NOT NULL,
            urgency TEXT NOT NULL,
            guide TEXT,
            reply TEXT,
            reason TEXT,
            decision TEXT NOT NULL
        )""")
    return db


def save(result, decision, file=FILE):
    with closing(connect(file)) as db, db:
        db.execute(
            "INSERT INTO tickets (ticket, category, urgency, guide, reply, reason, decision) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (result["ticket"], result["category"], result["urgency"], result["guide"],
             result["reply"], result["reason"], decision),
        )


def history(file=FILE):
    with closing(connect(file)) as db:
        return db.execute("SELECT id, urgency, category, decision, ticket FROM tickets "
                          "ORDER BY id DESC LIMIT 20").fetchall()
