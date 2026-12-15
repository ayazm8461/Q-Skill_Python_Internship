"""Voice-Activated Personal Assistant.

Run with voice:   python main.py
Run by typing:    python main.py --text
"""

import datetime
import queue
import re
import sys

import features
import speech

ASSISTANT_NAME = "Nova"

HELP_TEXT = (
    "I can tell the time and date, check the weather, read the news, "
    "play music, open YouTube or Facebook, search Google, set reminders "
    "and tell jokes. Say exit to stop."
)


def greet():
    hour = datetime.datetime.now().hour
    if hour < 12:
        part = "Good morning"
    elif hour < 17:
        part = "Good afternoon"
    else:
        part = "Good evening"
    speech.speak(f"{part}! I am {ASSISTANT_NAME}, your personal assistant. How can I help you?")


def speak_pending_reminders():
    """Say any reminders whose time has come."""
    while True:
        try:
            task = features.reminder_queue.get_nowait()
        except queue.Empty:
            break
        speech.speak(f"Reminder: {task}")


def handle_command(command):
    """Do what the user asked. Returns False when it is time to quit."""
    # Fix common speech-recognition spellings
    command = command.replace("face book", "facebook").replace("you tube", "youtube")
    words = command.split()

    if {"exit", "quit", "bye", "goodbye"} & set(words) or "stop listening" in command:
        speech.speak("Goodbye! Have a great day.")
        return False

    if any(word.startswith("remind") for word in words):
        speech.speak(features.set_reminder(command))

    elif "weather" in words or "temperature" in words:
        match = re.search(r"(?:weather|temperature) (?:in|at|of|for) ([a-z ]+)", command)
        city = match.group(1).strip() if match else features.DEFAULT_CITY
        speech.speak(features.get_weather(city))

    elif "news" in words or "headlines" in words:
        speech.speak(features.get_news())

    elif "play" in words:
        match = re.search(r"play (.+)", command)
        query = match.group(1).strip() if match else ""
        if query in ("music", "some music", "a song", "songs", "song"):
            query = ""
        speech.speak(features.play_music(query))

    elif "open" in words:
        speech.speak(features.open_site(command))

    elif "search" in words or "google" in words:
        match = re.search(r"(?:search|google)(?: for)? (.+)", command)
        if match:
            speech.speak(features.google_search(match.group(1).strip()))
        else:
            speech.speak("What should I search for?")

    elif "time" in words:
        speech.speak(features.get_time())

    elif "date" in words:
        speech.speak(features.get_date())

    elif "joke" in words:
        speech.speak(features.tell_joke())

    elif {"hello", "hi", "hey"} & set(words):
        speech.speak("Hello! How can I help you?")

    elif "name" in words:
        speech.speak(f"My name is {ASSISTANT_NAME}.")

    elif "help" in words or "what can you do" in command:
        speech.speak(HELP_TEXT)

    else:
        speech.speak("Sorry, I did not understand that. Say help to hear what I can do.")

    return True


def main():
    if "--text" in sys.argv:
        speech.use_text_mode()
    if not speech.MIC_AVAILABLE:
        print("Microphone not available - using typing mode. Type your commands.")

    greet()
    while True:
        speak_pending_reminders()
        command = speech.listen()
        if not command:
            continue
        print(f"You said: {command}")
        if not handle_command(command):
            break


if __name__ == "__main__":
    main()
