# SkillLessonsAPI

Simple Flask backend for storing lessons in a single Markdown file.

## What it does

- `POST /lessons` accepts one lesson or multiple lessons.
- New lessons are appended to `Lessons.md` as Markdown bullet points.
- Existing lessons are skipped so duplicates are not added.
- `GET /lessons` returns the current contents of `Lessons.md`.

## Setup

```bash
cd /Users/musaqureshi/Documents/SkillLessonsAPI
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Run the app

```bash
cd /Users/musaqureshi/Documents/SkillLessonsAPI
source venv/bin/activate
python app.py
```

The app runs on `http://127.0.0.1:5000`.

## API

### `POST /lessons`

Accepts either a single lesson:

```json
{
  "lesson": "Learn Flask routing"
}
```

Or multiple lessons:

```json
{
  "lessons": [
    "Learn Flask routing",
    "Validate incoming payloads"
  ]
}
```

Example request:

```bash
curl -X POST http://127.0.0.1:5000/lessons \
  -H "Content-Type: application/json" \
  -d '{"lessons":["Learn Flask routing","Validate incoming payloads"]}'
```

Example response:

```json
{
  "added": [
    "Learn Flask routing",
    "Validate incoming payloads"
  ],
  "message": "Lessons processed successfully.",
  "skipped": []
}
```

If a lesson already exists in `Lessons.md`, it is returned in `skipped` instead of being appended again.

### `GET /lessons`

Returns the raw Markdown contents of `Lessons.md`.

Example request:

```bash
curl http://127.0.0.1:5000/lessons
```

Example response:

```md
- Learn Flask routing
- Validate incoming payloads
```

## Run tests

```bash
cd /Users/musaqureshi/Documents/SkillLessonsAPI
source venv/bin/activate
python -m unittest -v
```
