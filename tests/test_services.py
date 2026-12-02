import unittest
import tempfile
from pathlib import Path
from db import database

class DatabaseSmokeTest(unittest.TestCase):
    def test_database_initialization(self):
        old_path = database.DB_PATH
        with tempfile.TemporaryDirectory() as tmp:
            database.DB_PATH = Path(tmp) / "test.db"
            database.initialize_database()
            conn = database.get_connection()
            try:
                tables = {r["name"] for r in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'")}
                self.assertTrue({"users", "competitions", "participants",
                                 "registrations", "results"}.issubset(tables))
                self.assertEqual(conn.execute(
                    "SELECT COUNT(*) FROM user_roles").fetchone()[0], 3)
            finally:
                conn.close()
        database.DB_PATH = old_path

if __name__ == "__main__":
    unittest.main()
