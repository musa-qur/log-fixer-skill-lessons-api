import tempfile
import unittest
from pathlib import Path

from app import create_app


class LessonsApiTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.lessons_file = Path(self.temp_dir.name) / "Lessons.md"
        self.app = create_app(self.lessons_file)
        self.client = self.app.test_client()

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_get_returns_empty_file_when_missing(self) -> None:
        response = self.client.get("/lessons")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data.decode("utf-8"), "")

    def test_post_appends_multiple_new_lessons(self) -> None:
        response = self.client.post(
            "/lessons",
            json={"lessons": ["First lesson", "Second lesson"]},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["added"], ["First lesson", "Second lesson"])
        self.assertEqual(
            self.lessons_file.read_text(encoding="utf-8"),
            "- First lesson\n- Second lesson\n",
        )

    def test_post_skips_existing_lessons(self) -> None:
        self.lessons_file.write_text("- Existing lesson\n", encoding="utf-8")

        response = self.client.post(
            "/lessons",
            json={"lessons": ["Existing lesson", "New lesson"]},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["added"], ["New lesson"])
        self.assertEqual(response.get_json()["skipped"], ["Existing lesson"])
        self.assertEqual(
            self.lessons_file.read_text(encoding="utf-8"),
            "- Existing lesson\n- New lesson\n",
        )

    def test_post_rejects_invalid_payload(self) -> None:
        response = self.client.post("/lessons", json={"lessons": ["", 123]})

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.get_json())


if __name__ == "__main__":
    unittest.main()
