"""Weather app backend (Flask).

- Serves the single-page frontend from /public (locally; Vercel serves it from its CDN).
- Exposes GET /api/weather?city=<name>  or  /api/weather?lat=<lat>&lon=<lon>
- Keeps the OpenWeather API key on the server (never sent to the browser).
"""

import os
from pathlib import Path

import requests
from flask import Flask, jsonify, request

# Load .env for local development only. On Vercel, set the variable in the dashboard.
try:
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).resolve().parent / ".env", override=True)
except ImportError:
    pass

BASE_DIR = Path(__file__).resolve().parent
OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"

app = Flask(
    __name__,
    static_folder=str(BASE_DIR / "public"),
    static_url_path="",
)


@app.get("/")
def index():
    # Used for local dev; on Vercel, public/index.html is served directly.
    return app.send_static_file("index.html")


@app.get("/api/weather")
def weather():
    api_key = os.getenv("OPENWEATHER_API_KEY", "").strip()
    if not api_key:
        return jsonify(error="Server is missing OPENWEATHER_API_KEY."), 500

    city = request.args.get("city", "").strip()
    lat = request.args.get("lat", "").strip()
    lon = request.args.get("lon", "").strip()

    params = {"appid": api_key, "units": "metric"}

    if lat and lon:
        try:
            params["lat"] = float(lat)
            params["lon"] = float(lon)
        except ValueError:
            return jsonify(error="Invalid coordinates."), 400
    elif city:
        params["q"] = city
    else:
        return jsonify(error="Please enter a city name."), 400

    try:
        resp = requests.get(OPENWEATHER_URL, params=params, timeout=15)
        data = resp.json()
    except requests.exceptions.Timeout:
        return jsonify(error="Request timed out. Please try again."), 504
    except requests.exceptions.ConnectionError:
        return jsonify(error="Could not reach the weather service."), 502
    except (requests.exceptions.RequestException, ValueError) as exc:
        return jsonify(error=f"Request error: {exc}"), 502

    if resp.status_code == 200:
        return jsonify(
            city=data["name"],
            country=data["sys"]["country"],
            temp=data["main"]["temp"],
            feels_like=data["main"]["feels_like"],
            condition=data["weather"][0]["description"].title(),
            icon=data["weather"][0]["icon"],
            humidity=data["main"]["humidity"],
            wind_speed=data["wind"]["speed"],
            pressure=data["main"]["pressure"],
        )

    messages = {
        401: "Invalid API key. Please check your OpenWeather API key.",
        404: "City not found. Please check the spelling.",
        429: "API request limit exceeded. Try again later.",
    }
    message = messages.get(
        resp.status_code,
        f"Weather API error: {data.get('message', 'Unknown error')}",
    )
    return jsonify(error=message), resp.status_code


if __name__ == "__main__":
    app.run(debug=True, port=5000)
