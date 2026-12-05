
import requests
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from the project folder
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(env_path, override=True)

api_key = os.getenv("OPENWEATHER_API_KEY", "").strip()

if not api_key:
    print("ERROR: API key not found in .env")
    raise SystemExit

print("API key loaded successfully")
print("Key length:", len(api_key))
print("Key preview:", api_key[:4] + "..." + api_key[-4:])

url = "https://api.openweathermap.org/data/2.5/weather"

params = {
    "q": "Tirupati,IN",
    "appid": api_key,
    "units": "metric"
}

try:
    response = requests.get(url, params=params, timeout=15)

    print("HTTP Status:", response.status_code)

    data = response.json()

    if response.status_code == 200:
        print("SUCCESS!")
        print("City:", data["name"])
        print("Temperature:", data["main"]["temp"], "°C")
        print("Weather:", data["weather"][0]["description"])

    else:
        print("API Error:", data.get("message", "Unknown error"))

except requests.RequestException as error:
    print("Connection error:", error)
