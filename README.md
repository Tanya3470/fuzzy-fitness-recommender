# Fuzzy Logic Fitness Recommendation System

Recommends a workout intensity (rest, light, moderate, intense) from **sleep hours**, **daily steps** and **activity level** using a **Mamdani fuzzy inference system**.

## How it works
1. **Fuzzification**: each input is mapped to trapezoidal membership functions (e.g. sleep: poor / okay / good).
2. **Rule evaluation**: 27 IF-AND-AND-THEN rules, AND = `min`.
3. **Aggregation**: clipped output sets are combined with `max`.
4. **Defuzzification**: centroid of the aggregated shape gives an intensity score from 0 to 100.

Safety rule: poor sleep caps the recommendation at light activity.

## Project structure
```
app.py            Flask REST API + static hosting
fuzzy_engine.py   Fuzzy logic engine (pure Python)
static/index.html Frontend (HTML/CSS/JS, charts drawn with SVG)
tests/            pytest unit tests
```

## Run locally
```bash
pip install -r requirements.txt
python app.py          # open http://localhost:5000
pytest                 # run tests
```

## API
`POST /api/recommend` with `{"sleep": 7, "steps": 8000, "activity": 6}`
returns score, label, advice, memberships, fired rules and the aggregated curve.
`GET /api/variables`, `GET /api/rules`.

## Tech
Python, Flask, vanilla JavaScript.
