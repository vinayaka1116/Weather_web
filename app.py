from flask import Flask, render_template, request
import requests
from collections import defaultdict

app = Flask(__name__)

API_KEY = "47ffa6ecca1f3ecfcf9e5af41a6069e0"

@app.route("/", methods=["GET", "POST"])
def home():
    city = "Mumbai"

    if request.method == "POST":
        city = request.form.get("city")

    # CURRENT WEATHER
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
    res = requests.get(url).json()

    if str(res.get("cod")) != "200":
        return f"Error: {res.get('message')}"

    weather = {
        "city": city,
        "temp": res["main"]["temp"],
        "desc": res["weather"][0]["description"],
        "humidity": res["main"]["humidity"],
        "wind": res["wind"]["speed"],
        "icon": res["weather"][0]["icon"]
    }

    # FORECAST (5 DAYS)
    forecast_url = f"https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}&units=metric"
    forecast = requests.get(forecast_url).json()

    # HOURLY (next few hours)
    hourly = []
    for item in forecast["list"][:6]:
        hourly.append({
            "time": item["dt_txt"][11:16],
            "temp": item["main"]["temp"],
            "icon": item["weather"][0]["icon"]
        })

    # DAILY FORECAST
    daily_data = defaultdict(list)

    for item in forecast["list"]:
        date = item["dt_txt"].split(" ")[0]
        daily_data[date].append(item)

    daily = []
    for date, items in list(daily_data.items())[:7]:
        temps = [i["main"]["temp"] for i in items]

        daily.append({
            "date": date,
            "temp": round(sum(temps)/len(temps), 1),
            "icon": items[0]["weather"][0]["icon"]
        })

    return render_template(
        "dashboard.html",
        weather=weather,
        hourly=hourly,
        daily=daily
    )


if __name__ == "__main__":
    app.run(debug=True)