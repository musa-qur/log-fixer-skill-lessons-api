from pathlib import Path

from flask import Flask, Response, jsonify, request


BASE_DIR = Path(__file__).resolve().parent
LESSONS_FILE = BASE_DIR / "Lessons.md"


def create_app(lessons_file: Path | None = None) -> Flask:
    app = Flask(__name__)
    app.config["LESSONS_FILE"] = Path(lessons_file) if lessons_file else LESSONS_FILE

    def ensure_lessons_file() -> Path:
        file_path = app.config["LESSONS_FILE"]
        file_path.touch(exist_ok=True)
        return file_path

    def read_existing_lessons() -> set[str]:
        file_path = ensure_lessons_file()
        lessons: set[str] = set()

        for line in file_path.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if stripped.startswith("- "):
                lessons.add(stripped[2:].strip())

        return lessons

    def normalize_payload() -> list[str]:
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            raise ValueError("JSON body must be an object.")

        if "lessons" in payload:
            raw_lessons = payload["lessons"]
        elif "lesson" in payload:
            raw_lessons = [payload["lesson"]]
        else:
            raise ValueError("Payload must include 'lessons' or 'lesson'.")

        if not isinstance(raw_lessons, list):
            raise ValueError("'lessons' must be a list of strings.")

        cleaned_lessons: list[str] = []
        seen_in_payload: set[str] = set()

        for item in raw_lessons:
            if not isinstance(item, str):
                raise ValueError("Each lesson must be a string.")

            cleaned = item.strip()
            if not cleaned:
                raise ValueError("Lessons cannot be empty.")

            if cleaned not in seen_in_payload:
                cleaned_lessons.append(cleaned)
                seen_in_payload.add(cleaned)

        if not cleaned_lessons:
            raise ValueError("At least one lesson is required.")

        return cleaned_lessons

    @app.get("/lessons")
    def get_lessons() -> Response:
        file_path = ensure_lessons_file()
        return Response(file_path.read_text(encoding="utf-8"), mimetype="text/markdown")

    @app.post("/lessons")
    def add_lessons():
        try:
            requested_lessons = normalize_payload()
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

        existing_lessons = read_existing_lessons()
        new_lessons = [lesson for lesson in requested_lessons if lesson not in existing_lessons]
        skipped_lessons = [lesson for lesson in requested_lessons if lesson in existing_lessons]

        if new_lessons:
            file_path = ensure_lessons_file()
            with file_path.open("a", encoding="utf-8") as file_handle:
                for lesson in new_lessons:
                    file_handle.write(f"- {lesson}\n")

        return (
            jsonify(
                {
                    "added": new_lessons,
                    "skipped": skipped_lessons,
                    "message": "Lessons processed successfully.",
                }
            ),
            200,
        )

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
