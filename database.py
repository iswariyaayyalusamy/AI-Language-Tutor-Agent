# import sqlite3


# DB_NAME = "ai_language_tutor.db"

# def get_connection():
#     return sqlite3.connect(DB_NAME, check_same_thread=False)

# def init_db():
#     conn = get_connection()
#     cursor = conn.cursor()
    
#     cursor.execute('''
#         CREATE TABLE IF NOT EXISTS users (
#             id INTEGER PRIMARY KEY AUTOINCREMENT,
#             username TEXT UNIQUE NOT NULL,
#             email TEXT,
#             password TEXT NOT NULL,
#             preferred_language TEXT DEFAULT 'Spanish',
#             proficiency_level TEXT DEFAULT 'Beginner'
#         )
#     ''')
    
#     cursor.execute('''
#         CREATE TABLE IF NOT EXISTS user_progress (
#             id INTEGER PRIMARY KEY AUTOINCREMENT,
#             user_id INTEGER,
#             language TEXT,
#             lessons INTEGER DEFAULT 0,
#             quiz_score REAL DEFAULT 0.0,
#             streak INTEGER DEFAULT 1,
#             study_time REAL DEFAULT 0.0,
#             FOREIGN KEY (user_id) REFERENCES users(id),
#             UNIQUE(user_id, language)
#         )
#     ''')
    
#     conn.commit()
#     conn.close()

# def register_user(username, password, preferred_language, proficiency_level, email=""):
#     conn = get_connection()
#     cursor = conn.cursor()
#     try:
#         cursor.execute(
#             "INSERT INTO users (username, email, password, preferred_language, proficiency_level) VALUES (?, ?, ?, ?, ?)",
#             (username, email, password, preferred_language, proficiency_level)
#         )
#         user_id = cursor.lastrowid
        
#         cursor.execute(
#             "INSERT INTO user_progress (user_id, language, lessons, quiz_score, streak, study_time) VALUES (?, ?, ?, ?, ?, ?)",
#             (user_id, preferred_language, 0, 0.0, 1, 0.0)
#         )
        
#         conn.commit()
#         return True, "Registered successfully!"
#     except sqlite3.IntegrityError:
#         return False, "Username already exists."
#     finally:
#         conn.close()

# def authenticate_user(username, password):
#     conn = get_connection()
#     cursor = conn.cursor()
#     cursor.execute("SELECT id, username, email, preferred_language, proficiency_level FROM users WHERE username = ? AND password = ?", (username, password))
#     row = cursor.fetchone()
#     conn.close()
#     if row:
#         return {
#             "id": row[0],
#             "username": row[1],
#             "email": row[2],
#             "preferred_language": row[3],
#             "proficiency_level": row[4]
#         }
#     return None

# def update_user_preferences(user_id, language, level):
#     conn = get_connection()
#     cursor = conn.cursor()
#     cursor.execute("UPDATE users SET preferred_language = ?, proficiency_level = ? WHERE id = ?", (language, level, user_id))
    
#     cursor.execute(
#         "INSERT OR IGNORE INTO user_progress (user_id, language, lessons, quiz_score, streak, study_time) VALUES (?, ?, 0, 0.0, 1, 0.0)",
#         (user_id, language)
#     )
    
#     conn.commit()
#     conn.close()

# def get_user_progress(user_id, language):
#     conn = get_connection()
#     cursor = conn.cursor()
#     cursor.execute("SELECT lessons, quiz_score, streak, study_time FROM user_progress WHERE user_id = ? AND language = ?", (user_id, language))
#     row = cursor.fetchone()
    
#     if not row:
#         cursor.execute(
#             "INSERT INTO user_progress (user_id, language, lessons, quiz_score, streak, study_time) VALUES (?, ?, ?, ?, ?, ?)",
#             (user_id, language, 0, 0.0, 1, 0.0)
#         )
#         conn.commit()
#         row = (0, 0.0, 1, 0.0)
        
#     conn.close()
#     return {
#         "lessons": row[0],
#         "quiz_score": row[1],
#         "streak": row[2],
#         "study_time": row[3]
#     }

# def increment_user_progress(user_id, language, lessons_add=0, study_time_add=0.0, new_quiz_score=None):
#     conn = get_connection()
#     cursor = conn.cursor()
    
#     cursor.execute(
#         "INSERT OR IGNORE INTO user_progress (user_id, language, lessons, quiz_score, streak, study_time) VALUES (?, ?, 0, 0.0, 1, 0.0)",
#         (user_id, language)
#     )
    
#     cursor.execute("SELECT lessons, study_time, quiz_score FROM user_progress WHERE user_id = ? AND language = ?", (user_id, language))
#     row = cursor.fetchone()
    
#     if row:
#         current_lessons, current_time, current_score = row
#         new_lessons = current_lessons + lessons_add
#         new_time = round(current_time + study_time_add, 2)
#         final_score = new_quiz_score if new_quiz_score is not None else current_score
        
#         cursor.execute(
#             "UPDATE user_progress SET lessons = ?, study_time = ?, quiz_score = ? WHERE user_id = ? AND language = ?",
#             (new_lessons, new_time, final_score, user_id, language)
#         )
#         conn.commit()
    
#     conn.close()

# def get_user_activities(user_id, language=None):
#     conn = get_connection()
#     cursor = conn.cursor()
    
#     if language:
#         cursor.execute(
#             "SELECT language, lessons, quiz_score, streak, study_time FROM user_progress WHERE user_id = ? AND language = ?",
#             (user_id, language)
#         )
#     else:
#         cursor.execute(
#             "SELECT language, lessons, quiz_score, streak, study_time FROM user_progress WHERE user_id = ?",
#             (user_id,)
#         )
        
#     rows = cursor.fetchall()
#     conn.close()
    
#     activities = []
#     for row in rows:
#         activities.append({
#             "language": row[0],
#             "lessons": row[1],
#             "quiz_score": row[2],
#             "streak": row[3],
#             "study_time": row[4]
#         })
#     return activities
import sqlite3
from datetime import date

DB_NAME = "ai_language_tutor.db"


def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            preferred_language TEXT DEFAULT 'French',
            proficiency_level TEXT DEFAULT 'Intermediate',
            role TEXT DEFAULT 'user',
            is_active INTEGER DEFAULT 1,
            daily_lesson_limit INTEGER DEFAULT 10
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            language TEXT NOT NULL,
            lessons REAL DEFAULT 0.0,
            quiz_score REAL DEFAULT 0.0,
            streak INTEGER DEFAULT 1,
            study_time REAL DEFAULT 0.0,
            last_updated TEXT,
            UNIQUE(user_id, language),
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)

    # Safe migrations for existing SQLite databases
    migrations = [
        "ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'user'",
        "ALTER TABLE users ADD COLUMN is_active INTEGER DEFAULT 1",
        "ALTER TABLE users ADD COLUMN daily_lesson_limit INTEGER DEFAULT 10",
        "ALTER TABLE user_progress ADD COLUMN last_updated TEXT",
    ]
    for query in migrations:
        try:
            cursor.execute(query)
        except sqlite3.OperationalError:
            pass

    conn.commit()
    conn.close()


def register_user(username, email, password, preferred_language="French", proficiency_level="Intermediate"):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO users (username, email, password, preferred_language, proficiency_level, role, is_active, daily_lesson_limit)
            VALUES (?, ?, ?, ?, ?, 'user', 1, 10)
            """,
            (username, email, password, preferred_language, proficiency_level),
        )
        conn.commit()
        return True, "Account created successfully! Please log in."
    except sqlite3.IntegrityError:
        return False, "Username or email already exists."
    finally:
        conn.close()


def authenticate_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, username, email, preferred_language, proficiency_level, role, is_active, daily_lesson_limit
        FROM users
        WHERE username = ? AND password = ?
        """,
        (username, password),
    )
    row = cursor.fetchone()
    conn.close()

    if not row:
        return None, "Invalid username or password."

    is_active = bool(row[6]) if row[6] is not None else True
    if not is_active:
        return None, "Your account has been suspended by an administrator."

    user_data = {
        "id": row[0],
        "username": row[1],
        "email": row[2],
        "preferred_language": row[3] or "French",
        "proficiency_level": row[4] or "Intermediate",
        "role": row[5] or "user",
        "is_active": is_active,
        "daily_lesson_limit": row[7] if row[7] is not None else 10,
    }
    return user_data, "Login successful!"


def update_user_preferences(user_id, preferred_language, proficiency_level):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET preferred_language = ?, proficiency_level = ? WHERE id = ?",
        (preferred_language, proficiency_level, user_id),
    )
    conn.commit()
    conn.close()


def get_all_users():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, username, email, preferred_language, proficiency_level, role, is_active, daily_lesson_limit
        FROM users
        ORDER BY id ASC
        """
    )
    rows = cursor.fetchall()
    conn.close()

    return [
        {
            "id": r[0],
            "username": r[1],
            "email": r[2],
            "preferred_language": r[3] or "French",
            "proficiency_level": r[4] or "Intermediate",
            "role": r[5] or "user",
            "is_active": bool(r[6]) if r[6] is not None else True,
            "daily_lesson_limit": r[7] if r[7] is not None else 10,
        }
        for r in rows
    ]


def set_user_restrictions(target_user_id, role, is_active, daily_lesson_limit):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE users
        SET role = ?, is_active = ?, daily_lesson_limit = ?
        WHERE id = ?
        """,
        (role, 1 if is_active else 0, int(daily_lesson_limit), target_user_id),
    )
    conn.commit()
    conn.close()


def can_user_study(user):
    if not user:
        return False, "Please log in first."

    if not user.get("is_active", True):
        return False, "Your account is suspended. Contact an admin."

    # Admins have unrestricted access
    if user.get("role") == "admin":
        return True, ""

    limit = user.get("daily_lesson_limit", 10)
    today_str = str(date.today())

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT SUM(lessons) FROM user_progress WHERE user_id = ? AND last_updated = ?",
        (user["id"], today_str),
    )
    today_lessons = cursor.fetchone()[0] or 0.0
    conn.close()

    if today_lessons >= limit:
        return False, f"Daily lesson limit reached ({limit} lessons/day)."

    return True, ""


def get_user_progress(user_id, language):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT lessons, quiz_score, streak, study_time FROM user_progress WHERE user_id = ? AND language = ?",
        (user_id, language),
    )
    row = cursor.fetchone()
    conn.close()

    if row:
        return {"lessons": row[0], "quiz_score": row[1], "streak": row[2], "study_time": row[3]}
    return {"lessons": 0.0, "quiz_score": 0.0, "streak": 1, "study_time": 0.0}


def get_user_activities(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT language, lessons, quiz_score, streak, study_time, last_updated FROM user_progress WHERE user_id = ?",
        (user_id,),
    )
    rows = cursor.fetchall()
    conn.close()

    return [
        {
            "Language": r[0],
            "Lessons": round(r[1], 2),
            "Quiz Score (%)": round(r[2], 1),
            "Streak (Days)": r[3],
            "Study Time (hrs)": round(r[4], 2),
            "Last Active": r[5] or "N/A",
        }
        for r in rows
    ]


def increment_user_progress(user_id, language, lessons_add=0.0, quiz_score=None, study_time_add=0.0):
    conn = get_connection()
    cursor = conn.cursor()
    today_str = str(date.today())

    cursor.execute(
        "SELECT lessons, quiz_score, streak, study_time FROM user_progress WHERE user_id = ? AND language = ?",
        (user_id, language),
    )
    row = cursor.fetchone()

    if row:
        new_lessons = row[0] + lessons_add
        new_quiz = quiz_score if quiz_score is not None else row[1]
        new_study = row[3] + study_time_add
        cursor.execute(
            """
            UPDATE user_progress
            SET lessons = ?, quiz_score = ?, study_time = ?, last_updated = ?
            WHERE user_id = ? AND language = ?
            """,
            (new_lessons, new_quiz, new_study, today_str, user_id, language),
        )
    else:
        cursor.execute(
            """
            INSERT INTO user_progress (user_id, language, lessons, quiz_score, streak, study_time, last_updated)
            VALUES (?, ?, ?, ?, 1, ?, ?)
            """,
            (user_id, language, lessons_add, quiz_score or 0.0, study_time_add, today_str),
        )

    conn.commit()
    conn.close()