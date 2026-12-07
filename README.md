# Pitch Deck Generator

> Project #60 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

Write a short brief and get a structured seven-slide investor pitch deck, with a Markdown export. Works offline; optional OpenAI polish when a key is configured.

## Features

- Seven-slide deck: title, problem, solution, market, traction, team, ask
- Deterministic copy generation that runs without any API key
- Optional OpenAI polish when OPENAI_API_KEY is set
- Save decks in SQLite and reopen them from the dashboard
- Markdown export for pasting into docs or a slide tool

## Run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. Data is stored in `app.db` (SQLite) next to the code.

## Routes

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Dashboard |
| GET | `/t/decks/` | List Decks |
| GET/POST | `/t/decks/new` | Create Deck |
| GET/POST | `/t/decks/<id>/edit` | Edit Deck |
| POST | `/t/decks/<id>/delete` | Delete Deck |
| GET/POST | `/generate` | Brief form |
| GET | `/decks/<id>` | View slides |
| GET | `/decks/<id>.md` | Markdown export |

## Test

```bash
python -m unittest -v
```

## Layout

| File | Purpose |
|------|---------|
| `app.py` | App spec, custom routes and business rules |
| `kit.py` | Shared dashboard, CRUD screens, validation and UI |
| `test_app.py` | Tests |
| `requirements.txt` | Flask |

## How it works

`build_slides()` turns the brief into a list of `(heading, bullets)` pairs with simple rules. The Flask routes store the brief and render the slides; the Markdown route flattens the same list, so the export can never drift from the on-screen deck.

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 3: AI-Powered.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/pitch-deck-generator)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t pitch-deck-generator .
docker run -p 8000:8000 -e PORT=8000 pitch-deck-generator
```
