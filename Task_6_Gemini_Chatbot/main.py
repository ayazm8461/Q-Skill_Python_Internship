"""Gemini chatbot with conversation memory and real-time information.

Run:  python main.py
"""

import os

from dotenv import load_dotenv

import memory
from assistant import DEFAULT_MODEL, GeminiAssistant, friendly_error

HELP_TEXT = """Commands:
  /new      start a fresh conversation (forgets everything)
  /history  show the conversation so far
  /help     show this list
  /exit     quit (your conversation is saved automatically)"""


def show_history(messages):
    if not messages:
        print("No messages yet.")
        return
    for message in messages:
        name = "You" if message["role"] == "user" else "Gemini"
        text = message["text"].replace("\n", " ")
        print(f"{name}: {text[:120]}{'...' if len(text) > 120 else ''}")


def main():
    load_dotenv()                                   # reads your .env file
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "your_key_here":
        print("No API key found. Copy .env.example to .env and put your key in it.")
        return

    model = os.getenv("GEMINI_MODEL", DEFAULT_MODEL).strip()
    use_search = os.getenv("USE_GOOGLE_SEARCH", "true").strip().lower() in ("1", "true", "yes")

    saved = memory.load_history()
    bot = GeminiAssistant(api_key, model, use_search, history=saved)

    mode = "Google Search" if use_search else "free live-data tools (weather and crypto)"
    print(f"Gemini Chatbot | model: {model} | live data: {mode}")
    if saved:
        print(f"Loaded {len(saved)} earlier messages from your last chat.")
    print("Type /help for commands.\n")

    while True:
        try:
            user_text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not user_text:
            continue

        command = user_text.lower()
        if command in ("/exit", "/quit"):
            break
        if command == "/help":
            print(HELP_TEXT)
            continue
        if command == "/history":
            show_history(bot.messages)
            continue
        if command == "/new":
            bot.reset()
            memory.save_history(bot.messages)
            print("Started a new conversation.\n")
            continue

        try:
            reply = bot.ask(user_text)
        except Exception as error:                  # keep the chat alive on any problem
            print(f"\n{friendly_error(error, use_search)}\n")
            continue

        print(f"\nGemini: {reply.text}\n")
        if reply.queries:
            print("  Searched Google for: " + "; ".join(reply.queries))
        if reply.tools_used:
            print("  Live data tools used: " + "; ".join(reply.tools_used))
        for title, link in reply.sources[:5]:
            print(f"  Source: {title} - {link}")
        if reply.queries or reply.tools_used or reply.sources:
            print()

        memory.save_history(bot.messages)

    print("Goodbye! Your conversation was saved.")


if __name__ == "__main__":
    main()