import os
import sqlite3

db = sqlite3.connect(os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.db"))
rows = db.execute("SELECT created_at, name, email, message FROM messages ORDER BY id DESC").fetchall()
db.close()

if not rows:
    print("No messages yet.")
for created, name, email, message in rows:
    print(f"\n[{created} UTC] {name} <{email}>\n{message}")
