# Task 5: Sentiment Analysis Web App

## Objective
A Flask web application that classifies user-entered text as positive, negative
or neutral using TextBlob, and displays polarity and subjectivity scores.

## Features
- Web page with a text box and instant results
- Classification: Positive, Negative or Neutral
- Polarity score (-1 to +1) and subjectivity score (0 to 1) with visual bars
- JSON API endpoint for other programs
- Input validation (empty text, text longer than 5000 characters)
- Automated tests with pytest

## How It Works
1. The user submits text through the form.
2. Flask validates the input.
3. TextBlob calculates polarity and subjectivity.
4. The label is decided by the polarity: above 0.1 is Positive, below -0.1 is
   Negative, otherwise Neutral.
5. The result is shown on the page.

## Project Structure
```
Task_5_Sentiment_Analysis/
├── app.py
├── test_app.py
├── requirements.txt
├── templates/index.html
└── static/style.css
```

## How to Run
```
pip install -r requirements.txt
python app.py
```
Then open http://127.0.0.1:5000 in your browser.

Run the tests:
```
python -m pytest
```

## API Example
Request:
```
POST /api/analyze
{"text": "I love this, it is wonderful!"}
```
Response:
```
{"label": "Positive", "polarity": 0.75, "subjectivity": 0.8}
```
Invalid input returns HTTP status 400 with an error message.

## Limitations
- TextBlob uses a fixed word dictionary, so it misses sarcasm and context
  (for example, "Oh great, another delay." is scored as positive).
- English text only.
- Very short text gives less reliable scores.

## Technologies Used
Python, Flask, TextBlob, HTML, CSS, pytest