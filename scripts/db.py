#!/usr/bin/env python3
"""Database query utility - avoids shell escaping issues."""
import sqlite3
import sys
import json

DB_PATH = 'bonnie_messages.db'

def query(sql, as_json=False):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(sql)
    rows = cursor.fetchall()
    conn.close()

    if as_json:
        return json.dumps([dict(row) for row in rows], indent=2, ensure_ascii=False)
    return rows

def show(sql):
    rows = query(sql)
    for row in rows:
        print(dict(row))

if __name__ == '__main__':
    if len(sys.argv) > 1:
        sql = ' '.join(sys.argv[1:])
        print(query(sql, as_json=True))
