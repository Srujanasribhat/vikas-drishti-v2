"""Local account authentication for Vikas Drishti.
New self-registered accounts are activated immediately; no email/SMS OTP is used.
"""
import sqlite3, hashlib, secrets, time
from pathlib import Path

from backend.permissions import NGO_VIEWER, normalize_role

# Resolve the account database relative to this project, not the process CWD.
# Streamlit reruns and alternate launch shortcuts must always use the same DB.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / 'data' / 'vikas_drishti_accounts.db'

def _db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.execute("""CREATE TABLE IF NOT EXISTS accounts (
        id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL, contact TEXT UNIQUE NOT NULL,
        contact_type TEXT NOT NULL, verified INTEGER NOT NULL DEFAULT 1,
        role TEXT NOT NULL DEFAULT 'NGO / Viewer', created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
    # Server-side login sessions so a browser refresh does not sign the user out.
    con.execute("""CREATE TABLE IF NOT EXISTS login_sessions (
        token_hash TEXT PRIMARY KEY, username TEXT NOT NULL, expires_at REAL NOT NULL)""")
    # NGO and Viewer are one merged role: migrate any older account rows.
    con.execute("UPDATE accounts SET role=? WHERE lower(role) IN ('ngo','viewer','ngo & viewer','ngo/viewer','ngo and viewer')", (NGO_VIEWER,))
    con.commit()
    return con

def _hash(password):
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 180000).hex()
    return f'{salt}${digest}'

def _check(password, stored):
    try:
        salt, digest = stored.split('$', 1)
        actual = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 180000).hex()
        return secrets.compare_digest(actual, digest)
    except Exception:
        return False

def create_account(username, password, contact, contact_type='Email'):
    """Create an immediately active account; contact is collected but not verified."""
    username = (username or '').strip()
    contact = (contact or '').strip()
    if len(username) < 3:
        return False, 'Username must be at least 3 characters.'
    if len(password or '') < 8:
        return False, 'Password must be at least 8 characters.'
    if not contact:
        return False, 'Enter an email address or phone number.'
    if contact_type not in ('Email', 'Phone'):
        contact_type = 'Email'
    con = _db()
    try:
        con.execute('INSERT INTO accounts(username,password_hash,contact,contact_type,verified,role) VALUES(?,?,?,?,1,?)',
                    (username, _hash(password), contact, contact_type, NGO_VIEWER))
        con.commit()
        return True, 'Account created successfully.'
    except sqlite3.IntegrityError:
        return False, 'That username or email/phone is already registered.'
    finally:
        con.close()

def authenticate(username, password):
    con = _db()
    try:
        row = con.execute('SELECT username,password_hash,role FROM accounts WHERE username=?',
                          ((username or '').strip(),)).fetchone()
        if not row or not _check(password or '', row[1]):
            return False, 'The username or password is incorrect.', None
        # NGO and Viewer are one merged role; other roles are returned unchanged.
        normalized_role = normalize_role(row[2])
        return True, 'Signed in successfully.', {'username': row[0], 'role': normalized_role}
    finally:
        con.close()


def get_account_role(username):
    """Authoritative, normalized role for a username straight from the account database
    (None if the account does not exist). The app re-checks this on every run so a
    session value can never grant more than the stored account role."""
    con = _db()
    try:
        row = con.execute('SELECT role FROM accounts WHERE username=?', ((username or '').strip(),)).fetchone()
        return normalize_role(row[0]) if row else None
    finally:
        con.close()


def ensure_demo_accounts():
    """Create predictable local demo logins once; never overwrite an existing account."""
    demo_accounts = [
        ("admin", "Admin@123", "Administrator"),
        ("administrator", "Admin@123", "Administrator"),
        ("viewer", "Viewer@123", NGO_VIEWER),
        ("ngo", "Ngo@123", NGO_VIEWER),
        ("officer1", "officer123", "Government Officer"),
        ("dataanalyst", "Analyst@123", "Data Analyst"),
    ]
    con = _db()
    try:
        for username, password, role in demo_accounts:
            exists = con.execute("SELECT 1 FROM accounts WHERE username=?", (username,)).fetchone()
            if not exists:
                contact = f"{username}@demo.vikasdrishti.local"
                con.execute(
                    "INSERT INTO accounts(username,password_hash,contact,contact_type,verified,role) VALUES(?,?,?,?,1,?)",
                    (username, _hash(password), contact, "Email", role),
                )
        con.commit()
    finally:
        con.close()


# ───────────── persistent login sessions (survive browser refresh) ─────────────
SESSION_TTL_SECONDS = 7 * 24 * 3600


def _token_hash(token):
    return hashlib.sha256((token or '').encode()).hexdigest()


def create_login_session(username):
    """Create a random session token for an authenticated user. Only its hash is stored."""
    token = secrets.token_urlsafe(32)
    con = _db()
    try:
        con.execute('DELETE FROM login_sessions WHERE expires_at < ?', (time.time(),))
        con.execute('INSERT INTO login_sessions(token_hash,username,expires_at) VALUES(?,?,?)',
                    (_token_hash(token), (username or '').strip(), time.time() + SESSION_TTL_SECONDS))
        con.commit()
        return token
    finally:
        con.close()


def username_for_session(token):
    """Return the username for a valid, unexpired session token, else None."""
    if not token:
        return None
    con = _db()
    try:
        row = con.execute('SELECT username,expires_at FROM login_sessions WHERE token_hash=?',
                          (_token_hash(token),)).fetchone()
        if not row or row[1] < time.time():
            return None
        return row[0]
    finally:
        con.close()


def delete_login_session(token):
    """Invalidate a session token (used by Logout)."""
    if not token:
        return
    con = _db()
    try:
        con.execute('DELETE FROM login_sessions WHERE token_hash=?', (_token_hash(token),))
        con.commit()
    finally:
        con.close()
