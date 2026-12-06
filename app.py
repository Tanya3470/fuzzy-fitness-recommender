from flask import Flask, jsonify, request, send_from_directory
from fuzzy_engine import VARIABLES, RULES, recommend, trap

app = Flask(__name__, static_folder="static")

@app.get("/")
def index():
    return send_from_directory("static", "index.html")

@app.post("/api/recommend")
def api_recommend():
    data = request.get_json(silent=True) or {}
    try:
        return jsonify(recommend(data["sleep"], data["steps"], data["activity"]))
    except KeyError as e:
        return jsonify(error=f"Missing field: {e.args[0]}"), 400
    except (ValueError, TypeError) as e:
        return jsonify(error=str(e)), 400

@app.get("/api/variables")
def api_variables():
    out = {}
    for name, v in VARIABLES.items():
        lo, hi = v["range"]
        xs = [lo + (hi - lo) * i / 100 for i in range(101)]
        out[name] = {"range": v["range"], "unit": v["unit"],
                     "curves": {t: [round(trap(x, *p), 3) for x in xs] for t, p in v["terms"].items()}}
    return jsonify(out)

@app.get("/api/rules")
def api_rules():
    return jsonify(RULES)

if __name__ == "__main__":
    app.run(debug=True, port=5000)
