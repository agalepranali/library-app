import sqlite3, os

path = os.path.join(os.getcwd(), 'abhyas_academy', 'db.sqlite3')
print('db file', path, 'exists?', os.path.exists(path))
if os.path.exists(path):
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
    print(cur.fetchall())
    conn.close()
