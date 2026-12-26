"""Accounts, logins and each person's work, in one SQLite file (data/coaching.sqlite3).

Tables:
  users     one row per person: name, role ('trainee' or 'trainer'), password hash + salt
  sessions  one row per login: the SHA-256 of the cookie token (the token itself is never stored)
  work      one row per person and lesson: the notes text, the "done" mark, when it last changed

Passwords use scrypt with a random salt - the same scheme as NEON GRID (unit 8): deliberately slow,
so a copied database is expensive to attack. Only Python's standard library.
"""
import hashlib
import hmac
import secrets
import sqlite3
import time

SESSION_DAYS = 30
ROLES = ("trainee", "trainer")

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id       INTEGER PRIMARY KEY,
    name     TEXT NOT NULL UNIQUE COLLATE NOCASE,
    role     TEXT NOT NULL CHECK (role IN ('trainee', 'trainer')),
    salt     BLOB NOT NULL,
    pw_hash  BLOB NOT NULL,
    created  REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS sessions (
    token_hash TEXT PRIMARY KEY,
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created    REAL NOT NULL,
    last_seen  REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS work (
    user_id  INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    lesson   TEXT NOT NULL,
    text     TEXT,                      -- NULL: never saved, the empty template applies
    done     INTEGER NOT NULL DEFAULT 0,
    updated  REAL NOT NULL,
    PRIMARY KEY (user_id, lesson)
);
"""


class Store:
    def __init__(self, path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with self._db() as db:
            db.executescript(SCHEMA)
            db.execute("PRAGMA journal_mode=WAL")

    def _db(self):
        # one short-lived connection per call: safe with the threading HTTP server
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        return db

    # ------------------------------------------------------------ passwords

    @staticmethod
    def _hash(password, salt):
        return hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2 ** 14, r=8, p=1, dklen=32)

    @staticmethod
    def _token_hash(token):
        return hashlib.sha256(token.encode("ascii")).hexdigest()

    # ------------------------------------------------------------ users

    def count_users(self):
        with self._db() as db:
            return db.execute("SELECT COUNT(*) FROM users").fetchone()[0]

    def add_user(self, name, password, role="trainee"):
        name = name.strip()
        if not name or len(name) > 40:
            raise ValueError("name")
        if len(password) < 4:
            raise ValueError("password")
        if role not in ROLES:
            raise ValueError("role")
        salt = secrets.token_bytes(16)
        try:
            with self._db() as db:
                cur = db.execute("INSERT INTO users (name, role, salt, pw_hash, created) VALUES (?,?,?,?,?)",
                                 (name, role, salt, self._hash(password, salt), time.time()))
                return cur.lastrowid
        except sqlite3.IntegrityError:
            raise ValueError("exists")

    def set_password(self, user_id, password):
        if len(password) < 4:
            raise ValueError("password")
        salt = secrets.token_bytes(16)
        with self._db() as db:
            db.execute("UPDATE users SET salt=?, pw_hash=? WHERE id=?", (salt, self._hash(password, salt), user_id))
            db.execute("DELETE FROM sessions WHERE user_id=?", (user_id,))   # log out everywhere

    def delete_user(self, user_id):
        with self._db() as db:
            db.execute("DELETE FROM users WHERE id=?", (user_id,))

    def user(self, user_id):
        with self._db() as db:
            r = db.execute("SELECT id, name, role, created FROM users WHERE id=?", (user_id,)).fetchone()
            return dict(r) if r else None

    def users(self):
        with self._db() as db:
            return [dict(r) for r in db.execute("SELECT id, name, role, created FROM users ORDER BY role DESC, name")]

    def check_password(self, name, password):
        """The user's row if name and password match, else None (same time either way)."""
        with self._db() as db:
            r = db.execute("SELECT * FROM users WHERE name=?", (name.strip(),)).fetchone()
        salt = r["salt"] if r else secrets.token_bytes(16)
        h = self._hash(password, salt)
        if r and hmac.compare_digest(h, r["pw_hash"]):
            return {"id": r["id"], "name": r["name"], "role": r["role"]}
        return None

    # ------------------------------------------------------------ sessions

    def new_session(self, user_id):
        token = secrets.token_urlsafe(32)
        now = time.time()
        with self._db() as db:
            db.execute("INSERT INTO sessions VALUES (?,?,?,?)", (self._token_hash(token), user_id, now, now))
            db.execute("DELETE FROM sessions WHERE last_seen < ?", (now - SESSION_DAYS * 86400,))
        return token

    def session_user(self, token):
        if not token:
            return None
        now = time.time()
        th = self._token_hash(token)
        with self._db() as db:
            r = db.execute("SELECT u.id, u.name, u.role, s.last_seen FROM sessions s JOIN users u ON u.id = s.user_id "
                           "WHERE s.token_hash=?", (th,)).fetchone()
            if not r or r["last_seen"] < now - SESSION_DAYS * 86400:
                return None
            if now - r["last_seen"] > 600:
                db.execute("UPDATE sessions SET last_seen=? WHERE token_hash=?", (now, th))
            return {"id": r["id"], "name": r["name"], "role": r["role"]}

    def end_session(self, token):
        if token:
            with self._db() as db:
                db.execute("DELETE FROM sessions WHERE token_hash=?", (self._token_hash(token),))

    # ------------------------------------------------------------ work

    def work(self, user_id, lesson):
        with self._db() as db:
            r = db.execute("SELECT text, done, updated FROM work WHERE user_id=? AND lesson=?",
                           (user_id, lesson)).fetchone()
            return dict(r) if r else {"text": None, "done": 0, "updated": 0.0}

    def all_work(self, user_id):
        with self._db() as db:
            return {r["lesson"]: dict(r) for r in
                    db.execute("SELECT lesson, text, done, updated FROM work WHERE user_id=?", (user_id,))}

    def save_notes(self, user_id, lesson, text, expect_updated=None):
        """Save the notes. With expect_updated: only if nobody saved in between (returns None if so)."""
        now = time.time()
        with self._db() as db:
            r = db.execute("SELECT updated FROM work WHERE user_id=? AND lesson=?", (user_id, lesson)).fetchone()
            cur = r["updated"] if r else 0.0
            if expect_updated is not None and abs(cur - expect_updated) > 1e-6:
                return None
            db.execute("INSERT INTO work (user_id, lesson, text, done, updated) VALUES (?,?,?,0,?) "
                       "ON CONFLICT(user_id, lesson) DO UPDATE SET text=excluded.text, updated=excluded.updated",
                       (user_id, lesson, text, now))
            return now

    def set_done(self, user_id, lesson, done):
        with self._db() as db:
            # 'updated' belongs to the notes (the editor's conflict check), so the mark leaves it alone
            db.execute("INSERT INTO work (user_id, lesson, text, done, updated) VALUES (?,?,NULL,?,0) "
                       "ON CONFLICT(user_id, lesson) DO UPDATE SET done=excluded.done",
                       (user_id, lesson, 1 if done else 0))
