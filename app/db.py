import sqlite3

from app import config

MAX_ID = 2**63 - 1


def get_conn():
    conn = sqlite3.connect(config.database_path())
    conn.row_factory = sqlite3.Row
    conn.execute(
        """CREATE TABLE IF NOT EXISTS groups (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT
        )"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS members (
            group_id INTEGER,
            name TEXT,
            position INTEGER
        )"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            group_id INTEGER,
            payer TEXT,
            amount TEXT,
            description TEXT
        )"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS expense_shares (
            expense_id INTEGER,
            name TEXT,
            position INTEGER
        )"""
    )
    return conn


def insert_group(name, participants):
    conn = get_conn()
    cursor = conn.execute("INSERT INTO groups (name) VALUES (?)", (name,))
    group_id = cursor.lastrowid
    for index, person in enumerate(participants):
        conn.execute(
            "INSERT INTO members (group_id, name, position) VALUES (?, ?, ?)",
            (group_id, person, index),
        )
    conn.commit()
    return group_id


def get_group(group_id):
    if group_id > MAX_ID:
        return None
    conn = get_conn()
    row = conn.execute("SELECT id, name FROM groups WHERE id = ?", (group_id,)).fetchone()
    if row is None:
        return None
    members = conn.execute(
        "SELECT name FROM members WHERE group_id = ? ORDER BY position", (group_id,)
    ).fetchall()
    return {
        "id": row["id"],
        "name": row["name"],
        "participants": [item["name"] for item in members],
    }


def insert_expense(group_id, payer, amount, description, participants):
    conn = get_conn()
    cursor = conn.execute(
        "INSERT INTO expenses (group_id, payer, amount, description) VALUES (?, ?, ?, ?)",
        (group_id, payer, amount, description),
    )
    expense_id = cursor.lastrowid
    for index, person in enumerate(participants):
        conn.execute(
            "INSERT INTO expense_shares (expense_id, name, position) VALUES (?, ?, ?)",
            (expense_id, person, index),
        )
    conn.commit()
    return expense_id


def list_expenses(group_id):
    conn = get_conn()
    rows = conn.execute(
        "SELECT id, payer, amount, description FROM expenses WHERE group_id = ? ORDER BY id",
        (group_id,),
    ).fetchall()
    expenses = []
    for row in rows:
        shares = conn.execute(
            "SELECT name FROM expense_shares WHERE expense_id = ? ORDER BY position", (row["id"],)
        ).fetchall()
        expenses.append(
            {
                "id": row["id"],
                "payer": row["payer"],
                "amount": row["amount"],
                "description": row["description"],
                "participants": [share["name"] for share in shares],
            }
        )
    return expenses
