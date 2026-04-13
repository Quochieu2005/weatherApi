from flask import Flask, render_template, request
import requests
import datetime

app = Flask(__name__)

API_KEY = "70d1e92883f88c95ae4fe3f754a0927f"  # ⚠️ Thay bằng API key của bạn
BASE_URL = "https://api.openweathermap.org/data/2.5/"

LANGUAGES = {
    "vi": {
        "title": "Dự báo thời tiết nâng cao",
        "search": "Tìm kiếm",
        "city": "Thành phố",
        "feels": "Cảm giác như",
        "min": "Thấp nhất",
        "max": "Cao nhất",
        "pressure": "Áp suất",
        "humidity": "Độ ẩm",
        "wind": "Gió",
        "sunrise": "Mặt trời mọc",
        "sunset": "Mặt trời lặn",
        "refresh": "Tự động cập nhật mỗi 5 phút",
        "forecast": "Dự báo 5 ngày",
        "not_found": "Không tìm thấy thành phố này!"
    },
    "en": {
        "title": "Advanced Weather Forecast",
        "search": "Search",
        "city": "City",
        "feels": "Feels like",
        "min": "Min",
        "max": "Max",
        "pressure": "Pressure",
        "humidity": "Humidity",
        "wind": "Wind",
        "sunrise": "Sunrise",
        "sunset": "Sunset",
        "refresh": "Auto refresh every 5 minutes",
        "forecast": "5-Day Forecast",
        "not_found": "City not found!"
    }
}


def get_weather(city, lang="en"):
    params = {"q": city, "appid": API_KEY, "units": "metric", "lang": lang}
    r = requests.get(BASE_URL + "weather", params=params)
    if r.status_code != 200:
        return None
    data = r.json()
    tz = data["timezone"]
    data["sys"]["sunrise_str"] = datetime.datetime.utcfromtimestamp(
        data["sys"]["sunrise"] + tz).strftime("%H:%M")
    data["sys"]["sunset_str"] = datetime.datetime.utcfromtimestamp(
        data["sys"]["sunset"] + tz).strftime("%H:%M")
    return data


def get_forecast(city, lang="en"):
    params = {"q": city, "appid": API_KEY, "units": "metric", "lang": lang}
    r = requests.get(BASE_URL + "forecast", params=params)
    if r.status_code != 200:
        return []
    data = r.json()
    forecast_data = []
    for item in data["list"]:
        dt = datetime.datetime.fromtimestamp(item["dt"])
        temp = item["main"]["temp"]
        forecast_data.append({
            "time": dt.strftime("%m-%d %H:%M"),
            "temp": temp,
            "desc": item["weather"][0]["description"],
            "icon": item["weather"][0]["icon"]
        })
    return forecast_data


@app.route("/", methods=["GET", "POST"])
def index():
    city = request.form.get("city", "Ho Chi Minh")
    lang = request.args.get("lang", "en")
    weather = get_weather(city, lang)
    forecast = get_forecast(city, lang)
    labels = LANGUAGES.get(lang, LANGUAGES["en"])
    return render_template("index.html", data=weather, forecast=forecast,
                           labels=labels, city=city, lang=lang)


if __name__ == "__main__":
    app.run(debug=True)
