"""Run with:  python -m pytest"""

from types import SimpleNamespace

import pytest
from google.genai import errors

import live_data
import memory
from assistant import MAX_MESSAGES, GeminiAssistant, friendly_error


# ---------- a pretend Gemini client, so tests need no internet or API key ----------
class FakeChats:
    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = []

    def create(self, model, config, history):
        call = {"model": model, "config": config, "history": history, "sent": None}
        self.calls.append(call)
        replies = self.replies

        class FakeChat:
            def send_message(self, text):
                call["sent"] = text
                result = replies.pop(0)
                if isinstance(result, Exception):
                    raise result
                return result

            def get_history(self):
                return []

        return FakeChat()


def make_bot(replies, **kwargs):
    chats = FakeChats(replies)
    client = SimpleNamespace(chats=chats)
    return GeminiAssistant("fake-key", client=client, **kwargs), chats


def reply(text):
    return SimpleNamespace(text=text, candidates=[], automatic_function_calling_history=None)


# ---------- conversation memory ----------
def test_bot_remembers_earlier_messages():
    bot, chats = make_bot([reply("Hi Ayaz!"), reply("Your name is Ayaz.")])
    bot.ask("My name is Ayaz")
    bot.ask("What is my name?")

    second_call = chats.calls[1]
    remembered = [content.parts[0].text for content in second_call["history"]]
    assert remembered == ["My name is Ayaz", "Hi Ayaz!"]
    assert second_call["sent"] == "What is my name?"


def test_failed_request_is_not_remembered():
    bot, _ = make_bot([RuntimeError("network down")])
    with pytest.raises(RuntimeError):
        bot.ask("Hello")
    assert bot.messages == []


def test_empty_answer_is_not_remembered():
    bot, _ = make_bot([reply("")])
    result = bot.ask("Hello")
    assert "could not produce" in result.text
    assert bot.messages == []


def test_reset_forgets_everything():
    bot, _ = make_bot([reply("Hello!")])
    bot.ask("Hi")
    bot.reset()
    assert bot.messages == []


def test_only_recent_messages_are_sent_and_start_with_user():
    history = []
    for i in range(60):
        history.append({"role": "user", "text": f"question {i}"})
        history.append({"role": "model", "text": f"answer {i}"})
    bot, _ = make_bot([], history=history)

    recent = bot._recent_messages()
    assert len(recent) <= MAX_MESSAGES
    assert recent[0]["role"] == "user"


# ---------- which live-data method is used ----------
def test_search_mode_uses_google_search_tool():
    bot, chats = make_bot([reply("ok")], use_search=True)
    bot.ask("price of bitcoin")
    tools = chats.calls[0]["config"].tools
    assert tools[0].google_search is not None


def test_free_mode_uses_python_functions():
    bot, chats = make_bot([reply("ok")], use_search=False)
    bot.ask("weather in Mumbai")
    tools = chats.calls[0]["config"].tools
    assert live_data.get_weather in tools and live_data.get_crypto_price in tools


# ---------- saving and loading history ----------
def test_history_round_trip(tmp_path):
    path = str(tmp_path / "history.json")
    messages = [{"role": "user", "text": "Hi"}, {"role": "model", "text": "Hello!"}]
    memory.save_history(messages, path)
    assert memory.load_history(path) == messages


def test_missing_history_file_gives_empty_list(tmp_path):
    assert memory.load_history(str(tmp_path / "nothing.json")) == []


def test_damaged_history_file_gives_empty_list(tmp_path):
    path = tmp_path / "history.json"
    path.write_text("{ this is not json", encoding="utf-8")
    assert memory.load_history(str(path)) == []


def test_invalid_entries_are_ignored(tmp_path):
    path = tmp_path / "history.json"
    path.write_text('[{"role": "user", "text": "ok"}, {"role": "hacker", "text": "x"}, 5]', encoding="utf-8")
    assert memory.load_history(str(path)) == [{"role": "user", "text": "ok"}]


# ---------- the live-data functions (internet is faked) ----------
class FakeResponse:
    def __init__(self, data, status=200):
        self._data, self.status_code = data, status

    def json(self):
        return self._data

    def raise_for_status(self):
        if self.status_code >= 400:
            raise live_data.requests.HTTPError("bad status")


def test_crypto_price_success(monkeypatch):
    monkeypatch.setattr(live_data.requests, "get",
                        lambda url, timeout: FakeResponse({"data": {"amount": "65000.50"}}))
    result = live_data.get_crypto_price("btc", "usd")
    assert result["price"] == "65000.50" and result["coin"] == "BTC"


def test_crypto_price_rejects_odd_input():
    assert "error" in live_data.get_crypto_price("../../admin", "USD")


def test_crypto_price_handles_server_error(monkeypatch):
    monkeypatch.setattr(live_data.requests, "get",
                        lambda url, timeout: FakeResponse({}, status=500))
    assert "error" in live_data.get_crypto_price("BTC", "USD")


def test_weather_success(monkeypatch):
    def fake_get(url, params, timeout):
        if "geocoding" in url:
            return FakeResponse({"results": [{"name": "Mumbai", "latitude": 19.0, "longitude": 72.8}]})
        return FakeResponse({"current": {"temperature_2m": 31.2, "weather_code": 2, "wind_speed_10m": 9.5}})

    monkeypatch.setattr(live_data.requests, "get", fake_get)
    result = live_data.get_weather("Mumbai")
    assert result["city"] == "Mumbai" and result["condition"] == "partly cloudy"


def test_weather_unknown_city(monkeypatch):
    monkeypatch.setattr(live_data.requests, "get", lambda url, params, timeout: FakeResponse({}))
    assert "error" in live_data.get_weather("Nowhereville")


def test_weather_no_internet(monkeypatch):
    def broken_get(url, params, timeout):
        raise live_data.requests.ConnectionError("offline")

    monkeypatch.setattr(live_data.requests, "get", broken_get)
    assert "error" in live_data.get_weather("Mumbai")


# ---------- friendly error messages ----------
def make_api_error(code, message):
    return errors.APIError(code, {"error": {"message": message, "status": "ERR"}})


def test_error_message_for_bad_key():
    text = friendly_error(make_api_error(400, "API key not valid. Please pass a valid API key."), True)
    assert "API key" in text


def test_error_message_for_quota_mentions_free_mode_when_search_is_on():
    text = friendly_error(make_api_error(429, "quota exceeded"), True)
    assert "USE_GOOGLE_SEARCH=false" in text


def test_error_message_for_unknown_problem():
    assert "RuntimeError" in friendly_error(RuntimeError("boom"), False)
