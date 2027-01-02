from fastapi import FastAPI, HTTPException
import requests
import sqlite3

app = FastAPI()
DB_NAME = "weather_history.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lat REAL,
            lon REAL,
            temperature_c REAL,
            windspeed_kmh REAL,
            time TEXT
        )
    """)
    conn.commit()
    conn.close()

# Create the table automatically when the server starts
init_db()

@app.get("/")
def home():
    return {"message": "Welcome to my Weather API! Try /weather, /history, or /docs"}

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "my_weather_app"}

@app.get("/weather")
def get_weather(lat: float = 28.61, lon: float = 77.21):
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true&timezone=auto"
    response = requests.get(url)
    if response.status_code != 200:
        raise HTTPException(status_code=502, detail="Could not fetch weather data")

    data = response.json()["current_weather"]

    # CREATE: Save this lookup permanently in SQLite
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO history (lat, lon, temperature_c, windspeed_kmh, time) VALUES (?, ?, ?, ?, ?)",
        (lat, lon, data["temperature"], data["windspeed"], data["time"])
    )
    conn.commit()
    conn.close()

    return {
        "lat": lat,
        "lon": lon,
        "temperature_c": data["temperature"],
        "windspeed_kmh": data["windspeed"],
        "time": data["time"]
    }

# READ: View all past weather lookups saved in the database
@app.get("/history")
def get_history():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM history ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

# DELETE: Remove a specific record by ID
@app.delete("/history/{record_id}")
def delete_history(record_id: int):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM history WHERE id = ?", (record_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Record {record_id} not found")
    return {"deleted_id": record_id}