import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import db
import generate_data
import tools


class EnsureDemoDataTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.original_db_path = db.DB_PATH
        self.original_generator_db_path = generate_data.DB_PATH
        test_db_path = Path(self.temp_dir.name) / "shopassist.db"
        db.DB_PATH = test_db_path
        generate_data.DB_PATH = test_db_path

    def tearDown(self):
        db.DB_PATH = self.original_db_path
        generate_data.DB_PATH = self.original_generator_db_path
        self.temp_dir.cleanup()

    def test_initializes_schema_and_seeds_once_without_wiping_tickets(self):
        generate_data.ensure_demo_data()
        self.assertEqual(db.query_one("SELECT COUNT(*) AS count FROM tickets")["count"], 300)

        created = tools.create_ticket("Test message")
        generate_data.ensure_demo_data()

        self.assertEqual(created["ticket_id"], "T00301")
        self.assertIsNotNone(db.query_one(
            "SELECT ticket_id FROM tickets WHERE ticket_id = ?", (created["ticket_id"],)))
        self.assertEqual(db.query_one("SELECT COUNT(*) AS count FROM tickets")["count"], 301)


if __name__ == "__main__":
    unittest.main()
