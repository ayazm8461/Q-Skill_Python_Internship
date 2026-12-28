"""Run with:  python -m pytest"""

from app import MAX_LENGTH, analyze_sentiment, app


def get_client():
    app.config["TESTING"] = True
    return app.test_client()


# ---------- the analysis function ----------
def test_positive_text():
    assert analyze_sentiment("I love this, it is wonderful!")["label"] == "Positive"


def test_negative_text():
    assert analyze_sentiment("I hate this, it is terrible and awful.")["label"] == "Negative"


def test_neutral_text():
    assert analyze_sentiment("The book is on the table.")["label"] == "Neutral"


def test_scores_are_in_range():
    result = analyze_sentiment("This is a great day")
    assert -1 <= result["polarity"] <= 1
    assert 0 <= result["subjectivity"] <= 1


# ---------- the web page ----------
def test_home_page_loads():
    response = get_client().get("/")
    assert response.status_code == 200
    assert b"Sentiment Analyzer" in response.data


def test_form_shows_result():
    response = get_client().post("/", data={"text": "I love this, it is wonderful!"})
    assert b"Positive" in response.data


def test_form_rejects_empty_text():
    response = get_client().post("/", data={"text": "   "})
    assert b"Please enter some text" in response.data


# ---------- the JSON API ----------
def test_api_returns_json():
    response = get_client().post("/api/analyze", json={"text": "I love this, it is wonderful!"})
    assert response.status_code == 200
    assert response.get_json()["label"] == "Positive"


def test_api_rejects_empty_text():
    response = get_client().post("/api/analyze", json={"text": ""})
    assert response.status_code == 400


def test_api_rejects_missing_text():
    response = get_client().post("/api/analyze", json={})
    assert response.status_code == 400


def test_api_rejects_too_long_text():
    response = get_client().post("/api/analyze", json={"text": "a" * (MAX_LENGTH + 1)})
    assert response.status_code == 400