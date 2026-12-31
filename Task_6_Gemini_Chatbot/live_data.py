"""Free live-data tools that Gemini can call.

Used when USE_GOOGLE_SEARCH=false (for example, if your Google project does not
have billing enabled). Gemini reads each function's name, type hints and docstring
to decide when to call it.
"""

import re

import requests

TIMEOUT = 8   # seconds to wait for the internet

WEATHER_CODES = {
    0: "clear sky", 1: "mainly clear", 2: "partly cloudy", 3: "overcast",
    45: "fog", 48: "fog", 51: "light drizzle", 53: "drizzle", 55: "heavy drizzle",
    61: "light rain", 63: "rain", 65: "heavy rain", 71: "light snow", 73: "snow",
    75: "heavy snow", 80: "rain showers", 81: "rain showers", 82: "heavy rain showers",
    95: "a thunderstorm", 96: "a thunderstorm with hail", 99: "a thunderstorm with hail",
}


def get_weather(city: str) -> dict:
    """Get the current weather for a city.

    Args:
        city: The name of the city, for example "Mumbai".

    Returns:
        A dictionary with the temperature in Celsius, the sky condition and the wind speed.
    """
    try:
        geo = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1},
            timeout=TIMEOUT,
        ).json()
        results = geo.get("results")
        if not results:
            return {"error": f"City not found: {city}"}
        place = results[0]

        data = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "current": "temperature_2m,weather_code,wind_speed_10m",
            },
            timeout=TIMEOUT,
        ).json()
        current = data["current"]
        return {
            "city": place["name"],
            "temperature_celsius": current["temperature_2m"],
            "condition": WEATHER_CODES.get(current["weather_code"], "unclear"),
            "wind_speed_kmh": current["wind_speed_10m"],
            "source": "Open-Meteo",
        }
    except (requests.RequestException, KeyError, ValueError):
        return {"error": "The weather service could not be reached right now."}


def get_crypto_price(coin: str, currency: str = "USD") -> dict:
    """Get the current market price of a cryptocurrency.

    Args:
        coin: The coin's ticker symbol, for example "BTC" for Bitcoin or "ETH" for Ethereum.
        currency: The currency code for the price, for example "USD" or "INR".

    Returns:
        A dictionary with the coin, the currency and the current price.
    """
    coin = coin.strip().upper()
    currency = currency.strip().upper()
    # Only letters and digits are allowed, so nothing odd can end up in the web address
    if not re.fullmatch(r"[A-Z0-9]{2,10}", coin) or not re.fullmatch(r"[A-Z]{3,5}", currency):
        return {"error": "Please use a ticker like BTC and a currency code like USD."}

    try:
        response = requests.get(
            f"https://api.coinbase.com/v2/prices/{coin}-{currency}/spot", timeout=TIMEOUT
        )
        response.raise_for_status()
        amount = response.json()["data"]["amount"]
        return {"coin": coin, "currency": currency, "price": amount, "source": "Coinbase"}
    except (requests.RequestException, KeyError, ValueError):
        return {"error": f"Could not get a price for {coin}-{currency}."}