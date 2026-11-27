import sqlite3

conn = sqlite3.connect("ai_language_tutor.db")
cursor = conn.cursor()

# 1. Add missing RBAC columns safely
migrations = [
    "ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'user'",
    "ALTER TABLE users ADD COLUMN is_active INTEGER DEFAULT 1",
    "ALTER TABLE users ADD COLUMN daily_lesson_limit INTEGER DEFAULT 10",
]
for sql in migrations:
    try:
        cursor.execute(sql)
    except sqlite3.OperationalError:
        pass  # Column already exists

# 2. Promote your user to admin
cursor.execute(
    "UPDATE users SET role = ? WHERE username = ?",
    ("admin", "iswariyaayyalusamy"),
)
conn.commit()
print("Rows updated:", cursor.rowcount)

# 3. Verify users table
for row in cursor.execute("SELECT id, username, role, is_active, daily_lesson_limit FROM users"):
    print(row)

conn.close()