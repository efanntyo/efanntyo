"""Original SQLite semantics control, not execution of the new Connection.changes."""
import json
import sqlite3
import sys

with sqlite3.connect(':memory:') as db:
    db.executescript('''
        CREATE TABLE source(id INTEGER PRIMARY KEY, value INTEGER);
        CREATE TABLE audit(id INTEGER);
        INSERT INTO source VALUES (1, 0), (2, 0);
        CREATE TRIGGER track AFTER UPDATE ON source BEGIN
          INSERT INTO audit VALUES (new.id);
        END;
    ''')
    before = db.total_changes
    db.execute('UPDATE source SET value = 1')
    count = db.execute('SELECT changes()').fetchone()[0]
    delta = db.total_changes - before
    assert (count, delta, db.execute('SELECT COUNT(*) FROM audit').fetchone()[0]) == (2, 4, 2)
    db.execute('UPDATE source SET value = 2 WHERE id = 999')
    zero = db.execute('SELECT changes()').fetchone()[0]
    assert zero == 0
    print(json.dumps({'python': sys.version.split()[0], 'sqlite': sqlite3.sqlite_version,
                      'direct_changes': count, 'total_changes_delta': delta,
                      'audit_rows': 2, 'unmatched_update_changes': zero}, indent=2))
