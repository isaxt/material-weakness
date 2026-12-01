"""Material Weakness: a design language with known deficiencies.

Run from the project folder:
    python -m flask --app app run --debug
then open http://127.0.0.1:5000

Pages render HTML templates; /api/... routes return JSON that the page's JavaScript draws.
All the data and model work lives in the ml/ folder, so this file stays short.
"""
import json
import secrets
import time
from pathlib import Path

from flask import Flask, Response, jsonify, redirect, render_template, request, session, url_for

from ml import dataset, experiment
from ml.data import list_tickers
from ml.sentiment import get_sentiment
from ml.spin import MOODS, MOOD_FOR_SENTIMENT, build_spin
from ml.stats import build_stats
from ml.voice import check_voice

app = Flask(__name__)
app.json.sort_keys = False  #keep dictionaries in the order we built them
DATA = Path(__file__).parent / "data"
PALETTE_FILE = DATA / "palette.json"


def _secret_key():
    #sessions (used so each visitor answers the experiment once) need a key that survives restarts
    path = DATA / ".secret_key"
    if not path.exists():
        path.write_text(secrets.token_hex(32))
    return path.read_text().strip()


app.secret_key = _secret_key()

#the sidebar: five pages, all about how finance charts and apps are designed
NAV = [("index", "Overview"), ("spin", "Spin Dashboard"), ("experiment_page", "Would you buy it?"),
       ("terminal", "Terminal vs. App"), ("rules", "Design rules")]


@app.context_processor
def inject_nav():
    #makes `nav` available in every template (for the sidebar)
    return {"nav": NAV}


def default_ticker():
    tickers = list_tickers()
    return tickers[0] if tickers else None


# ---------- pages ----------

@app.route("/")
def index():
    return render_template("index.html", exp=experiment.results())


@app.route("/rules")
def rules():
    palette = json.loads(PALETTE_FILE.read_text()) if PALETTE_FILE.exists() else None
    return render_template("rules.html", palette=palette)


#old addresses from the first version, so links and bookmarks still work
@app.route("/foundations")
@app.route("/voice")
@app.route("/neobank")
def old_rules_pages():
    return redirect(url_for("rules"))


@app.route("/results")
def old_results_page():
    return redirect(url_for("experiment_page", results=1))


@app.route("/spin")
def spin():
    return render_template("spin.html", tickers=list_tickers(), moods=MOODS)


@app.route("/terminal")
def terminal():
    return render_template("terminal.html", tickers=list_tickers())


@app.route("/experiment")
def experiment_page():
    #results show up once you've answered (or with ?results=1, for presenting)
    done = bool(session.get("answered"))
    show_results = done or request.args.get("results") == "1"
    context = {"done": done, "spec": None, "exp": experiment.results() if show_results else None}
    ticker = experiment.experiment_ticker()
    if done or show_results or ticker is None:
        return render_template("experiment.html", **context)
    mood = experiment.pick_condition()
    session.update({"exp_mood": mood, "exp_ticker": ticker, "exp_started": time.time()})
    spec = build_spin(ticker, mood, display_name="This stock")
    #only what's needed to draw the chart: no ticker, no mood name, no tricks, no truth
    keep = ("headline", "subhead", "labels", "values", "forecast", "forecast_only",
            "y_min", "y_max", "palette", "kpis")
    context["spec"] = {k: spec.get(k) for k in keep}
    return render_template("experiment.html", **context)


@app.route("/api/experiment/answer", methods=["POST"])
def experiment_answer():
    if session.get("answered"):
        return jsonify({"error": "You've already answered. Thanks!"}), 409
    mood, ticker = session.get("exp_mood"), session.get("exp_ticker")
    if not mood:
        return jsonify({"error": "Reload the page to get a chart first."}), 400
    body = request.get_json(silent=True) or {}
    seconds = round(time.time() - session.get("exp_started", time.time()), 1)
    try:
        experiment.save_answer(ticker, mood, body.get("buy"), body.get("perceived"), seconds)
    except (TypeError, ValueError) as err:
        return jsonify({"error": str(err)}), 400
    session["answered"] = True
    spec = build_spin(ticker, mood)
    return jsonify({"mood_name": spec["mood_name"], "ticker": ticker,
                    "tricks": spec["tricks"], "truth": spec["truth"]})


@app.route("/results.csv")
def results_csv():
    return Response(experiment.to_csv(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=experiment.csv"})


@app.errorhandler(404)
def not_found(err):
    return render_template("404.html"), 404


# ---------- JSON APIs (called by the JavaScript in static/js) ----------

@app.route("/api/spin")
def api_spin():
    ticker = request.args.get("ticker") or default_ticker()
    mood = request.args.get("mood", "honest")
    headline = request.args.get("headline", "").strip()
    sentiment = None
    if headline:
        #a typed headline overrides the dial: FinBERT picks the mood
        sentiment = get_sentiment(headline)
        mood = MOOD_FOR_SENTIMENT[sentiment["label"]]
    try:
        spec = build_spin(ticker, mood)
    except FileNotFoundError as err:
        return jsonify({"error": str(err)}), 404
    spec["sentiment"] = sentiment
    return jsonify(spec)


@app.route("/api/sentiment", methods=["POST"])
def api_sentiment():
    text = (request.get_json(silent=True) or {}).get("text", "")
    return jsonify(get_sentiment(text))


@app.route("/api/voice", methods=["POST"])
def api_voice():
    text = (request.get_json(silent=True) or {}).get("text", "")
    return jsonify(check_voice(text))


@app.route("/api/headline")
def api_headline():
    #a random real tweet from the Hugging Face dataset, with the label people gave it
    if not dataset.is_downloaded():
        return jsonify({"error": "The tweet dataset isn't downloaded. Run python3 start.py."}), 404
    return jsonify(dataset.random_row())


@app.route("/api/stats")
def api_stats():
    ticker = request.args.get("ticker") or default_ticker()
    try:
        return jsonify(build_stats(ticker))
    except FileNotFoundError as err:
        return jsonify({"error": str(err)}), 404


if __name__ == "__main__":
    app.run(debug=True)
