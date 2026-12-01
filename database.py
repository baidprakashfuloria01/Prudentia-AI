import sqlite3, hashlib, re, os, sys

# Absolute path anchored to this file's directory, so it doesn't matter
# which folder you launch `streamlit run` or `uvicorn` from — both
# processes always open the SAME database file.
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'finance_app.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # Updated Users Table
    c.execute('''CREATE TABLE IF NOT EXISTS users 
                 (username TEXT PRIMARY KEY, 
                  password TEXT, 
                  full_name TEXT, 
                  email TEXT, 
                  phone TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS history 
                 (username TEXT, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP, 
                  doc_type TEXT, risk_score INTEGER, report TEXT)''')
    conn.commit()
    conn.close()

# Ensure the schema exists the moment this module is imported by ANYTHING
# (dashboard.py, main.py, a one-off script) — not just when main.py's
# FastAPI startup event happens to fire. CREATE TABLE IF NOT EXISTS is
# idempotent so calling this on every import is safe.
init_db()

def hash_pass(p): return hashlib.sha256(str.encode(p)).hexdigest()

# New: Function to check password strength
def is_password_strong(password):
    if len(password) < 8: return False
    if not re.search("[a-z]", password): return False
    if not re.search("[A-Z]", password): return False
    if not re.search("[0-9]", password): return False
    if not re.search("[@$!%*?&#]", password): return False
    return True

def create_user(username, password, full_name, email, phone):
    """Returns (success: bool, error_message: str | None)."""
    try:
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute("INSERT INTO users (username, password, full_name, email, phone) VALUES (?,?,?,?,?)", 
                  (username, hash_pass(password), full_name, email, phone))
        conn.commit(); conn.close()
        return True, None
    except sqlite3.IntegrityError:
        # This is the ONLY case that actually means "username already exists"
        return False, "Username already exists."
    except Exception as e:
        print(f"!!! DB ERROR (create_user): {str(e)}", file=sys.stderr)
        return False, f"Registration failed: {str(e)}"

def login_user(u, p):
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username = ? AND password = ?", (u, hash_pass(p)))
    data = c.fetchone(); conn.close(); return data

def add_history(username, doc_type, risk_score, report):
    try:
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        c.execute("INSERT INTO history (username, doc_type, risk_score, report) VALUES (?,?,?,?)",
                  (username, doc_type, risk_score, report))
        conn.commit(); conn.close(); return True
    except Exception as e:
        print(f"!!! DB ERROR (add_history): {str(e)}", file=sys.stderr)
        return False

def get_history(username):
    conn = sqlite3.connect(DB_PATH); c = conn.cursor()
    c.execute("SELECT timestamp, doc_type, risk_score, report FROM history WHERE username = ? ORDER BY timestamp DESC",
               (username,))
    data = c.fetchall(); conn.close(); return data

def reset_password(contact, new_password):
    try:
        conn = sqlite3.connect(DB_PATH); c = conn.cursor()
        # Updates password where email or phone matches
        c.execute("UPDATE users SET password = ? WHERE email = ? OR phone = ?", 
                  (hash_pass(new_password), contact, contact))
        conn.commit(); conn.close(); return True
    except Exception as e:
        print(f"!!! DB ERROR (reset_password): {str(e)}", file=sys.stderr)
        return False
    
