"""Handles the assistant's voice: speaking (text-to-speech) and listening
(speech recognition). If no microphone is available, it falls back to typing."""

import speech_recognition as sr

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None

recognizer = sr.Recognizer()

# Check once at start-up whether a microphone can be used.
try:
    sr.Microphone()
    MIC_AVAILABLE = True
except Exception:
    MIC_AVAILABLE = False


def use_text_mode():
    """Switch to typing instead of using the microphone."""
    global MIC_AVAILABLE
    MIC_AVAILABLE = False


def speak(text):
    """Print the text and say it out loud."""
    print(f"Assistant: {text}")
    if pyttsx3 is None:
        return
    try:
        engine = pyttsx3.init()
        engine.setProperty("rate", 175)   # speaking speed
        engine.say(text)
        engine.runAndWait()
        engine.stop()
    except Exception as error:
        print(f"(Voice output problem: {error})")


def listen():
    """Listen to the user and return what they said as lowercase text.
    Returns an empty string if nothing was understood."""
    global MIC_AVAILABLE

    if not MIC_AVAILABLE:
        return input("You (type): ").strip().lower()

    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.3)
            print("Listening...")
            try:
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)
            except sr.WaitTimeoutError:
                return ""          # nobody spoke
    except OSError:
        print("Microphone problem. Switching to typing mode.")
        MIC_AVAILABLE = False
        return ""

    try:
        return recognizer.recognize_google(audio, language="en-IN").lower()
    except sr.UnknownValueError:
        return ""                  # speech was not clear
    except sr.RequestError:
        print("Speech service not reachable. Check your internet.")
        return ""
