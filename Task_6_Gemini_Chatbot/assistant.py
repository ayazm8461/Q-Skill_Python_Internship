"""The Gemini assistant: it remembers the conversation and can get live information."""

import datetime
from dataclasses import dataclass, field

from google import genai
from google.genai import errors, types

import live_data

DEFAULT_MODEL = "gemini-3.8-flash"
MAX_MESSAGES = 40      # how many past messages we send to the model each time

SYSTEM_PROMPT = (
    "You are a helpful, friendly assistant. Today's date is {today}. "
    "Use the conversation so far to answer follow-up questions. "
    "For questions about current events, prices or the weather, use your tools to get "
    "up-to-date information instead of guessing, and mention where it came from. "
    "Keep your answers short and clear."
)


@dataclass
class Reply:
    text: str
    queries: list = field(default_factory=list)      # Google searches the model ran
    sources: list = field(default_factory=list)      # (title, link) pairs
    tools_used: list = field(default_factory=list)   # live-data functions the model called


class GeminiAssistant:
    def __init__(self, api_key, model=DEFAULT_MODEL, use_search=True, history=None, client=None):
        self.client = client or genai.Client(api_key=api_key)
        self.model = model
        self.use_search = use_search
        self.messages = list(history or [])    # [{"role": "user"/"model", "text": "..."}]

    # ---------- memory ----------
    def _recent_messages(self):
        """The last MAX_MESSAGES messages, always starting with a user message."""
        recent = self.messages[-MAX_MESSAGES:]
        while recent and recent[0]["role"] != "user":
            recent = recent[1:]
        return recent

    def _history_contents(self):
        """Turn our saved messages into the format Gemini expects."""
        return [
            types.Content(role=m["role"], parts=[types.Part.from_text(text=m["text"])])
            for m in self._recent_messages()
        ]

    def reset(self):
        """Forget the whole conversation."""
        self.messages = []

    # ---------- real-time data ----------
    def _build_config(self):
        if self.use_search:
            tools = [types.Tool(google_search=types.GoogleSearch())]
        else:
            tools = [live_data.get_weather, live_data.get_crypto_price]

        today = datetime.date.today().strftime("%A, %d %B %Y")
        return types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT.format(today=today),
            tools=tools,
        )

    # ---------- asking ----------
    def ask(self, user_text):
        # A fresh chat is built each time from our saved messages, so we stay in control
        # of what is remembered (trimming, saving, resetting).
        history = self._history_contents()
        chat = self.client.chats.create(
            model=self.model,
            config=self._build_config(),
            history=history,
        )
        response = chat.send_message(user_text)

        text = (response.text or "").strip()
        if not text:
            return Reply("Sorry, I could not produce an answer for that. Please try rephrasing.")

        # Remember the exchange only after a successful answer
        self.messages.append({"role": "user", "text": user_text})
        self.messages.append({"role": "model", "text": text})

        queries, sources = _read_grounding(response)
        return Reply(text, queries, sources, _read_tools_used(chat, len(history)))


def _read_grounding(response):
    """Pull the Google searches and source links out of the response, if there are any."""
    try:
        metadata = response.candidates[0].grounding_metadata
    except (IndexError, TypeError, AttributeError):
        return [], []
    if not metadata:
        return [], []

    queries = list(metadata.web_search_queries or [])
    sources, seen = [], set()
    for chunk in metadata.grounding_chunks or []:
        web = getattr(chunk, "web", None)
        if web and web.uri and web.uri not in seen:
            seen.add(web.uri)
            sources.append((web.title or "source", web.uri))
    return queries, sources


def _read_tools_used(chat, start):
    """List the live-data functions Gemini called during this turn, like get_weather(city=Mumbai)."""
    used = []
    for content in chat.get_history()[start:]:       # only the turns added after our saved history
        for part in content.parts or []:
            call = getattr(part, "function_call", None)
            if call:
                args = ", ".join(f"{key}={value}" for key, value in (call.args or {}).items())
                used.append(f"{call.name}({args})")
    return used


def friendly_error(error, use_search):
    """Turn an API error into a short message a beginner can act on."""
    if isinstance(error, errors.APIError):
        code = error.code
        detail = (error.message or "").strip().splitlines()[0][:200] if error.message else ""
        search_hint = (
            " If Google Search is turned on, it may need a paid-tier project: "
            "try USE_GOOGLE_SEARCH=false in your .env file."
            if use_search else ""
        )
        if code == 400 and "API key" in detail:
            return "Your API key is not valid. Check GEMINI_API_KEY in your .env file."
        if code in (401, 403):
            return f"Access was refused ({code}). Check your API key and permissions.{search_hint}"
        if code == 404:
            return "That model was not found. Check GEMINI_MODEL in your .env file."
        if code == 429:
            return f"Too many requests or your quota is used up. Wait a minute and try again.{search_hint}"
        if code and code >= 500:
            return "Google's server is having trouble. Please try again in a moment."
        return f"The API returned an error ({code}): {detail}{search_hint}"
    return f"Something went wrong ({type(error).__name__}). Check your internet connection and try again."