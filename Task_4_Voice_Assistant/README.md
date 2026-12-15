# Task 4: Voice-Activated Personal Assistant

## Objective
Build a Python personal assistant that understands voice commands and replies
with speech, performing everyday tasks like reminders, weather, news and music.

## Features
- Tells the time and date
- Live weather for any city (Open-Meteo API)
- Reads top news headlines (BBC RSS feed)
- Plays music from a local folder or searches songs on YouTube
- Opens YouTube, Facebook, Google, Gmail and GitHub
- Google search by voice
- Voice reminders, e.g. "remind me to drink water in 10 minutes"
- Jokes and a help command
- Typing mode as a fallback when no microphone is available

## Project Structure
```
Task_4_Voice_Assistant/
├── main.py          # main loop and command handling
├── speech.py        # speech recognition and text-to-speech
├── features.py      # weather, news, music, reminders, etc.
├── requirements.txt
└── README.md
```

## How It Works
1. The microphone records the user's voice.
2. SpeechRecognition converts the speech to text using Google's Web Speech API.
3. `main.py` matches keywords in the text to decide the task.
4. `features.py` performs the task.
5. pyttsx3 speaks the answer out loud.

## Libraries Used
- SpeechRecognition (speech to text)
- pyttsx3 (text to speech)
- requests (weather and news APIs)
- PyAudio (microphone access)
- threading, queue, webbrowser, datetime (Python standard library)

## How to Run
1. Install the libraries:
   ```
   pip install -r requirements.txt
   ```
2. Run with voice:
   ```
   python main.py
   ```
   Or run in typing mode:
   ```
   python main.py --text
   ```

## Example Commands
- "What is the weather in Delhi"
- "Read the news"
- "Play despacito"
- "Open YouTube"
- "Remind me to stretch in 5 minutes"
- "Exit"

## Limitations
- Needs an internet connection for speech recognition, weather and news.
- Commands are matched by keywords, so it only understands the phrases it is built for.
- Reminders are lost if the program is closed.

## Future Improvements
- Wake word such as "Hey Nova"
- Save reminders to a file
- Graphical interface
- Wikipedia answers and email sending