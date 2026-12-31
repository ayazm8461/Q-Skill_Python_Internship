"""Saves and loads the conversation so the chatbot remembers between runs."""

import json
import os

HISTORY_FILE = "chat_history.json"


def load_history(path=HISTORY_FILE):
    """Return the saved messages, or an empty list if there is no usable file."""
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except (json.JSONDecodeError, OSError):
        return []                      # damaged file: start fresh instead of crashing

    messages = []
    if isinstance(data, list):
        for item in data:
            if (
                isinstance(item, dict)
                and item.get("role") in ("user", "model")
                and isinstance(item.get("text"), str)
            ):
                messages.append({"role": item["role"], "text": item["text"]})
    return messages


def save_history(messages, path=HISTORY_FILE):
    """Write the messages to disk (to a temporary file first, so a crash can't damage it)."""
    temp_path = path + ".tmp"
    with open(temp_path, "w", encoding="utf-8") as file:
        json.dump(messages, file, indent=2, ensure_ascii=False)
    os.replace(temp_path, path)