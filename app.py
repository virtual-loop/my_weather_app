import requests

# Coordinates for Delhi, India (you can change these to your city later!)
url = "https://api.open-meteo.com/v1/forecast?latitude=28.61&longitude=77.21&current_weather=true"

print("Fetching live weather data...")
response = requests.get(url)

if response.status_code == 200:
    data = response.json()
    current = data["current_weather"]
    print(f"Temperature: {current['temperature']}°C")
    print(f"Wind Speed: {current['windspeed']} km/h")
else:
    print("Error fetching weather! Status code:", response.status_code)