"""All the things the assistant can do. Each function returns a sentence
for the assistant to say."""

import datetime
import os
import queue
import random
import re
import threading
import urllib.parse
import webbrowser
import xml.etree.ElementTree as ET

import requests

# ---------------- Settings you can change ----------------
DEFAULT_CITY = "Moradabad"                      # change to your city
MUSIC_FOLDER = "music"                          # put .mp3 files here
NEWS_FEED = "https://feeds.bbci.co.uk/news/rss.xml"
REQUEST_TIMEOUT = 8                             # seconds to wait for internet

SITES = {
    "youtube": "https://www.youtube.com",
    "facebook": "https://www.facebook.com",
    "google": "https://www.google.com",
    "gmail": "https://mail.google.com",
    "github": "https://github.com",
}

JOKES = [
    "Why do programmers prefer dark mode? Because light attracts bugs.",
    "Why did the Python programmer wear glasses? Because he could not C sharp.",
    "I would tell you a UDP joke, but you might not get it.",
    "There are only 10 kinds of people: those who understand binary and those who do not.",
]

WEATHER_CODES = {
    0: "clear sky", 1: "mainly clear sky", 2: "partly cloudy sky", 3: "overcast sky",
    45: "fog", 48: "fog", 51: "light drizzle", 53: "drizzle", 55: "heavy drizzle",
    56: "freezing drizzle", 57: "freezing drizzle", 61: "light rain", 63: "rain",
    65: "heavy rain", 66: "freezing rain", 67: "freezing rain", 71: "light snow",
    73: "snow", 75: "heavy snow", 77: "snow grains", 80: "rain showers",
    81: "rain showers", 82: "heavy rain showers", 85: "snow showers",
    86: "snow showers", 95: "a thunderstorm", 96: "a thunderstorm with hail",
    99: "a thunderstorm with hail",
}

# Reminders wait here until the main loop speaks them.
reminder_queue = queue.Queue()


# ---------------- Time and date ----------------
def get_time():
    now = datetime.datetime.now().strftime("%I:%M %p").lstrip("0")
    return f"The time is {now}."


def get_date():
    today = datetime.datetime.now().strftime("%A, %d %B %Y")
    return f"Today is {today}."


# ---------------- Weather ----------------
def get_weather(city=DEFAULT_CITY):
    try:
        # Step 1: turn the city name into latitude and longitude
        geo = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1},
            timeout=REQUEST_TIMEOUT,
        ).json()
        if "results" not in geo:
            return f"Sorry, I could not find a city named {city}."
        place = geo["results"][0]

        # Step 2: ask for the current weather at that place
        data = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "current": "temperature_2m,weather_code,wind_speed_10m",
            },
            timeout=REQUEST_TIMEOUT,
        ).json()
        current = data["current"]
        sky = WEATHER_CODES.get(current["weather_code"], "unclear weather")
        return (
            f"In {place['name']} it is {current['temperature_2m']} degrees Celsius "
            f"with {sky}. Wind speed is {current['wind_speed_10m']} kilometres per hour."
        )
    except requests.RequestException:
        return "I could not reach the weather service. Please check your internet."
    except (KeyError, ValueError):
        return "Sorry, I got an unexpected reply from the weather service."


# ---------------- News ----------------
def get_news(count=5):
    try:
        response = requests.get(
            NEWS_FEED, timeout=REQUEST_TIMEOUT, headers={"User-Agent": "Mozilla/5.0"}
        )
        response.raise_for_status()
        root = ET.fromstring(response.content)
        titles = [item.findtext("title") for item in root.iter("item")]
        titles = [title for title in titles if title][:count]
        if not titles:
            return "I could not find any news right now."
        ordinals = ["First", "Second", "Third", "Fourth", "Fifth"]
        lines = [f"{ordinals[i]}, {title}." for i, title in enumerate(titles)]
        return "Here are the top headlines. " + " ".join(lines)
    except requests.RequestException:
        return "I could not reach the news service. Please check your internet."
    except ET.ParseError:
        return "Sorry, I could not read the news feed."


# ---------------- Music, YouTube, websites, search ----------------
def play_music(query=""):
    if query:
        url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(query)
        webbrowser.open(url)
        return f"Searching YouTube for {query}."

    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), MUSIC_FOLDER)
    songs = []
    if os.path.isdir(folder):
        songs = [f for f in os.listdir(folder) if f.lower().endswith((".mp3", ".wav"))]

    if not songs:
        webbrowser.open("https://www.youtube.com/results?search_query=latest+songs")
        return "I did not find songs in the music folder, so I opened YouTube for you."

    song = random.choice(songs)
    path = os.path.join(folder, song)
    if hasattr(os, "startfile"):          # Windows
        os.startfile(path)
    else:
        webbrowser.open(path)
    return f"Playing {os.path.splitext(song)[0]}."


def open_site(command):
    for name, url in SITES.items():
        if name in command:
            webbrowser.open(url)
            return f"Opening {name}."
    return "Sorry, I do not know that website yet."


def google_search(query):
    url = "https://www.google.com/search?q=" + urllib.parse.quote_plus(query)
    webbrowser.open(url)
    return f"Here is what I found on Google for {query}."


def tell_joke():
    return random.choice(JOKES)


# ---------------- Reminders ----------------
NUMBER_WORDS = {
    "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6",
    "seven": "7", "eight": "8", "nine": "9", "ten": "10", "fifteen": "15",
    "twenty": "20", "thirty": "30", "sixty": "60",
}
UNIT_SECONDS = {"second": 1, "minute": 60, "hour": 3600}

# "remind me to call mom in 10 minutes"
PATTERN_TASK_FIRST = re.compile(r"remind me to (.+) in (\d+|an?) (second|minute|hour)s?")
# "remind me in 10 minutes to call mom"
PATTERN_TIME_FIRST = re.compile(r"remind me in (\d+|an?) (second|minute|hour)s? to (.+)")


def _fire_reminder(task):
    print(f"\n[Reminder] {task}")
    reminder_queue.put(task)


def set_reminder(command):
    # turn "five" into "5" so both spoken styles work
    for word, digit in NUMBER_WORDS.items():
        command = re.sub(rf"\b{word}\b", digit, command)

    match = PATTERN_TASK_FIRST.search(command)
    if match:
        task, amount, unit = match.groups()
    else:
        match = PATTERN_TIME_FIRST.search(command)
        if not match:
            return "Please say it like this: remind me to drink water in 10 minutes."
        amount, unit, task = match.groups()

    amount = 1 if amount in ("a", "an") else int(amount)
    seconds = amount * UNIT_SECONDS[unit]

    timer = threading.Timer(seconds, _fire_reminder, args=[task])
    timer.daemon = True        # lets the program exit even if a timer is waiting
    timer.start()
    plural = "" if amount == 1 else "s"
    return f"Okay, I will remind you to {task} in {amount} {unit}{plural}."

