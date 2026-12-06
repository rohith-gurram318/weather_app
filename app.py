
import streamlit as st
import requests
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from the same folder as app.py
BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_PATH, override=True)

API_KEY = os.getenv("OPENWEATHER_API_KEY", "").strip()

# Page configuration

# GLASSMORPHISM CSS DESIGN

st.markdown("""
<style>

/* Main background */
.stApp {
    background:
        radial-gradient(circle at 10% 10%, #174a70, transparent 35%),
        radial-gradient(circle at 90% 90%, #164e63, transparent 35%),
        linear-gradient(135deg, #071426, #102b46);

    color: white;
}

/* Main container */
.block-container {
    max-width: 1200px;
    padding-top: 2rem;
}

/* Headings */
h1, h2, h3, p, label {
    color: white !important;
}

/* Glass cards */
.glass-card {
    background: rgba(255, 255, 255, 0.09);
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);

    border: 1px solid rgba(255, 255, 255, 0.18);
    border-radius: 22px;

    padding: 25px;
    margin-bottom: 18px;

    box-shadow: 0 8px 32px rgba(0,0,0,0.2);
}

/* Temperature */
.temperature {
    font-size: 65px;
    font-weight: 800;
    color: #ffffff;
}

/* Subtitles */
.subtitle {
    color: #b7cce2;
    font-size: 15px;
}

/* Search box */
.stTextInput input {
    border-radius: 14px;
    background: rgba(255,255,255,0.10);
    color: white;
    border: 1px solid rgba(255,255,255,0.2);
}

/* Buttons */
.stButton button {
    border-radius: 12px;
    background: #36a9d6;
    color: white;
    border: none;
    padding: 10px 22px;
    font-weight: bold;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: rgba(255,255,255,0.08);
    padding: 18px;
    border-radius: 18px;
    border: 1px solid rgba(255,255,255,0.15);
}

/* Metric text */
[data-testid="stMetricValue"] {
    color: white !important;
}

/* Dividers */
hr {
    border-color: rgba(255,255,255,0.15);
}

/* Mobile */
@media (max-width: 768px) {
    .temperature {
        font-size: 45px;
    }

    .block-container {
        padding: 1rem;
    }
}

</style>
""", unsafe_allow_html=True)

# Application title
st.title("🌦️ Weather Forecast App")
st.write("Check real-time weather information")

st.divider()

# City input
city = st.text_input(
    "Enter your city",
    placeholder="Example: Tirupati"
)

# Weather button
if st.button("Get Weather"):

    if not API_KEY:
        st.error("API key not found. Check your .env file.")

    elif not city.strip():
        st.warning("Please enter a city name.")

    else:

        url = "https://api.openweathermap.org/data/2.5/weather"

        params = {
            "q": city.strip(),
            "appid": API_KEY,
            "units": "metric"
        }

        try:

            response = requests.get(
                url,
                params=params,
                timeout=15
            )

            data = response.json()

            # Successful response
            if response.status_code == 200:

                st.success("Weather data retrieved successfully!")

                st.subheader(
                    f"📍 {data['name']}, {data['sys']['country']}"
                )

                # Temperature
                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        "🌡️ Temperature",
                        f"{data['main']['temp']} °C"
                    )

                with col2:
                    st.metric(
                        "🤗 Feels Like",
                        f"{data['main']['feels_like']} °C"
                    )

                st.divider()

                # Weather condition
                st.write(
                    "🌤️ Condition:",
                    data["weather"][0]["description"].title()
                )

                st.write(
                    "💧 Humidity:",
                    f"{data['main']['humidity']}%"
                )

                st.write(
                    "🌬️ Wind Speed:",
                    f"{data['wind']['speed']} m/s"
                )

                st.write(
                    "🔵 Pressure:",
                    f"{data['main']['pressure']} hPa"
                )

            # Error handling
            elif response.status_code == 401:
                st.error("Invalid API key. Please check your OpenWeather API key.")

            elif response.status_code == 404:
                st.error("City not found. Please check the spelling.")

            elif response.status_code == 429:
                st.error("API request limit exceeded. Try again later.")

            else:
                st.error(
                    f"Weather API error: {data.get('message', 'Unknown error')}"
                )

        except requests.exceptions.Timeout:
            st.error("Request timed out. Please try again.")

        except requests.exceptions.ConnectionError:
            st.error("No internet connection. Please check your network.")

        except requests.exceptions.RequestException as error:
            st.error(f"Request error: {error}")
