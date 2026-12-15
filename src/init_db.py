"""Создаёт базу данных SQLite из src/schema.sql и выводит таблицы."""
import sqlite3

from db.database import DB_PATH, SCHEMA_PATH


def init_db() -> sqlite3.Connection:
    """Создаёт/инициализирует БД по схеме, расположенной рядом с этим модулем."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not SCHEMA_PATH.is_file():
        raise FileNotFoundError(f"Не найден файл схемы базы данных: {SCHEMA_PATH}")

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        conn.commit()
    except Exception:
        conn.close()
        raise
    return conn


if __name__ == "__main__":
    conn = init_db()
    try:
        tables = [
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
            )
        ]
        for table in tables:
            count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            print(f"{table}: {count} записей")
    finally:
        conn.close()
