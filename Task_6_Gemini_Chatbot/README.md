# Gemini Chatbot with Memory and Real-Time Data

Built as Task 6 of my Python Developer internship at QSkill.

A command-line chatbot that uses Google's Gemini API. It remembers the whole
conversation (even after you close the program) and can answer real-time questions,
such as the current price of Bitcoin or the weather in Mumbai.

## Features
- Conversation memory: previous user messages and answers are sent with every request
- Memory is saved to `chat_history.json`, so it survives restarts
- Real-time data in two modes (switch with one line in `.env`):
  - `USE_GOOGLE_SEARCH=true`: Gemini's built-in "Grounding with Google Search" tool,
    with the search queries and source links shown under each answer
  - `USE_GOOGLE_SEARCH=false`: free live-data functions (weather from Open-Meteo,
    crypto prices from Coinbase) that Gemini calls through function calling
- Commands: `/new`, `/history`, `/help`, `/exit`
- Friendly error messages (bad API key, quota, no internet)
- Automated tests (no API key or internet needed)

## How It Works
1. You type a message.
2. The program rebuilds the chat from the saved messages and sends your new message.
3. If the question needs fresh information, Gemini uses Google Search (or calls a
   live-data function) and answers from that data.
4. The answer is shown and the conversation is saved to disk.

Language models have no built-in memory, so "remembering" means sending the earlier
messages again with each request. Only a limited number of recent messages
(`MAX_MESSAGES` in `assistant.py`) are sent, to keep requests small.

## Setup
1. Get an API key from Google AI Studio: https://aistudio.google.com/apikey
2. Install the libraries:
   ```
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and put your key in it:
   ```
   GEMINI_API_KEY=your_real_key
   GEMINI_MODEL=gemini-3.8-flash
   USE_GOOGLE_SEARCH=true
   ```
   Never upload `.env` to GitHub. It is listed in `.gitignore`.

## Run
```
python main.py
```

## Project Structure
```
├── main.py            # chat loop and commands
├── assistant.py       # Gemini calls, memory, Google Search / tools
├── live_data.py       # free weather and crypto functions
├── memory.py          # saves and loads the conversation
├── test_assistant.py  # automated tests
├── .env.example
└── requirements.txt
```

## Tests
```
python -m pytest
```

## Notes and Limitations
- Google Search grounding through the Gemini API is listed as a paid-tier feature on
  Google's pricing page (a monthly allowance of search requests is included). Without
  billing, use `USE_GOOGLE_SEARCH=false`. Check the current pricing page, as it changes.
- Google's older Custom Search JSON API is closed to new customers, so it is not used.
- The conversation is stored locally as plain text in `chat_history.json`.
- On the free tier, Google may use submitted content to improve its products, so do not
  type private information.
- Model names change over time. If you see "model not found", update `GEMINI_MODEL`.

## Technologies Used
Python, google-genai (Gemini API), python-dotenv, requests, pytest
