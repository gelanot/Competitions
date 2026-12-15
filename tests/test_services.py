import sys
import unittest
import tempfile
from pathlib import Path

# Позволяет запускать тесты из корня репозитория:
# python -m unittest discover -s tests
PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from db import database


class DatabaseSmokeTest(unittest.TestCase):
    def test_database_initialization(self):
        old_path = database.DB_PATH
        with tempfile.TemporaryDirectory() as tmp:
            database.DB_PATH = Path(tmp) / "test.db"
            database.initialize_database()
            conn = database.get_connection()
            try:
                tables = {
                    row["name"]
                    for row in conn.execute(
                        "SELECT name FROM sqlite_master WHERE type='table'"
                    )
                }
                self.assertTrue(
                    {"users", "competitions", "participants",
                     "registrations", "results"}.issubset(tables)
                )
                self.assertEqual(
                    conn.execute("SELECT COUNT(*) FROM user_roles").fetchone()[0], 3
                )
            finally:
                conn.close()
        database.DB_PATH = old_path


if __name__ == "__main__":
    unittest.main()
