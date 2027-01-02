from fastapi import FastAPI
import requests

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Welcome to my Weather API! Go to /weather to see live data."}

@app.get("/weather")
def get_weather(lat: float = 28.61, lon: float = 77.21):
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()["current_weather"]
        return {
            "temperature_c": data["temperature"],
            "windspeed_kmh": data["windspeed"],
            "time": data["time"]
        }
    return {"error": "Could not fetch weather"}

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "my_weather_app"}