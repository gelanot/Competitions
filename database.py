import hashlib
import os
import sqlite3
from pathlib import Path

# Все пути привязаны к расположению проекта, а не к текущей рабочей папке.
# database.py находится в src/db/, поэтому SRC_DIR указывает на src/.
SRC_DIR = Path(__file__).resolve().parents[1]
DB_PATH = SRC_DIR / "competitions.db"
SCHEMA_PATH = SRC_DIR / "schema.sql"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _password_hash(password):
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 200_000)
    return salt.hex() + "$" + digest.hex()


def initialize_database():
    """Создаёт схему только при необходимости и не удаляет существующие данные."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = get_connection()
    try:
        table = conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='user_roles'"
        ).fetchone()
        if not table:
            if not SCHEMA_PATH.exists():
                raise FileNotFoundError(
                    f"Не найден файл схемы базы данных: {SCHEMA_PATH}"
                )
            conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))

        # Гарантируем наличие стандартных ролей и видов спорта.
        for role in ("Administrator", "Judge", "Viewer"):
            conn.execute("INSERT OR IGNORE INTO user_roles(name) VALUES (?)", (role,))
        for sport in ("Бег 100 м", "Плавание 100 м", "Шахматы"):
            conn.execute("INSERT OR IGNORE INTO sports(name) VALUES (?)", (sport,))

        roles = {
            r["name"]: r["user_role_id"]
            for r in conn.execute("SELECT user_role_id, name FROM user_roles")
        }

        # Меняем только демонстрационные заглушки, не затрагивая настоящие хеши.
        demo_passwords = {
            "admin": ("admin123", "Administrator"),
            "judge1": ("judge123", "Judge"),
            "judge2": ("judge123", "Judge"),
            "viewer1": ("viewer123", "Viewer"),
        }
        for login, (password, role_name) in demo_passwords.items():
            row = conn.execute(
                "SELECT user_id, password_hash FROM users WHERE login = ?", (login,)
            ).fetchone()
            if row and str(row["password_hash"]).startswith("hash_"):
                conn.execute(
                    "UPDATE users SET password_hash=?, user_role=? WHERE user_id=?",
                    (_password_hash(password), roles[role_name], row["user_id"]),
                )

        admin = conn.execute(
            "SELECT user_id FROM users WHERE login='admin'"
        ).fetchone()
        if not admin:
            conn.execute(
                "INSERT INTO users(login, password_hash, user_role) VALUES (?, ?, ?)",
                ("admin", _password_hash("admin123"), roles["Administrator"]),
            )
        conn.commit()
    finally:
        conn.close()
