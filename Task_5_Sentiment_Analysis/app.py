"""Sentiment Analysis Web App built with Flask and TextBlob."""

from flask import Flask, jsonify, render_template, request
from textblob import TextBlob

app = Flask(__name__)

MAX_LENGTH = 5000     # longest text we accept
THRESHOLD = 0.1       # polarity above this = positive, below minus this = negative


def analyze_sentiment(text):
    """Analyze the text and return polarity, subjectivity and a label."""
    blob = TextBlob(text)
    polarity = round(blob.sentiment.polarity, 3)
    subjectivity = round(blob.sentiment.subjectivity, 3)

    if polarity > THRESHOLD:
        label = "Positive"
    elif polarity < -THRESHOLD:
        label = "Negative"
    else:
        label = "Neutral"

    return {"polarity": polarity, "subjectivity": subjectivity, "label": label}


def validate_text(text):
    """Return an error message if the text is not acceptable, otherwise None."""
    if not text or not text.strip():
        return "Please enter some text."
    if len(text) > MAX_LENGTH:
        return f"Text is too long. The maximum is {MAX_LENGTH} characters."
    return None


@app.route("/", methods=["GET", "POST"])
def home():
    """The web page: shows the form and, after submitting, the result."""
    result = None
    error = None
    text = ""

    if request.method == "POST":
        text = request.form.get("text", "")
        error = validate_text(text)
        if error is None:
            result = analyze_sentiment(text.strip())

    return render_template("index.html", result=result, error=error, text=text)


@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    """JSON API: send {"text": "..."} and get the analysis back as JSON."""
    data = request.get_json(silent=True) or {}
    text = data.get("text", "")
    if not isinstance(text, str):
        text = ""

    error = validate_text(text)
    if error:
        return jsonify({"error": error}), 400

    return jsonify(analyze_sentiment(text.strip()))


if __name__ == "__main__":
    app.run(debug=True)      # debug=True is for learning on your own PC only