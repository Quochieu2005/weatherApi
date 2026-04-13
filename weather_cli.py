import requests
import sys
import time
import datetime
from rich.console import Console
from rich.table import Table
from rich.live import Live
from rich.panel import Panel
from rich.text import Text

API_KEY = "70d1e92883f88c95ae4fe3f754a0927f"
API_URL = "https://api.openweathermap.org/data/2.5/weather"

console = Console()

# 🌍 Ngôn ngữ hiển thị
LANGUAGES = {
    "vi": {
        "temp": "Nhiệt độ",
        "feels_like": "Cảm giác như",
        "min": "Thấp nhất",
        "max": "Cao nhất",
        "pressure": "Áp suất",
        "humidity": "Độ ẩm",
        "sunrise": "Mặt trời mọc",
        "sunset": "Mặt trời lặn",
        "wind": "Gió",
        "weather": "Thời tiết",
        "updated": "Cập nhật lúc"
    },
    "en": {
        "temp": "Temperature",
        "feels_like": "Feels like",
        "min": "Min",
        "max": "Max",
        "pressure": "Pressure",
        "humidity": "Humidity",
        "sunrise": "Sunrise",
        "sunset": "Sunset",
        "wind": "Wind",
        "weather": "Weather",
        "updated": "Updated at"
    }
}

def fetch_weather(city, lang="en"):
    params = {"q": city, "appid": API_KEY, "units": "metric", "lang": lang}
    try:
        res = requests.get(API_URL, params=params, timeout=10)
        res.raise_for_status()
        return res.json()
    except requests.RequestException as e:
        console.print(f"[red]Lỗi khi gọi API:[/red] {e}")
        return None

def kelvin_to_celsius(temp_k):
    return temp_k - 273.15

def format_time(unix_time, timezone):
    local_time = datetime.datetime.utcfromtimestamp(unix_time + timezone)
    return local_time.strftime("%H:%M:%S")

def build_panel(data, lang="en", dark=True):
    L = LANGUAGES[lang]
    city = data["name"]
    country = data["sys"]["country"]
    weather = data["weather"][0]["description"].capitalize()
    temp = data["main"]["temp"]
    feels = data["main"]["feels_like"]
    tmin = data["main"]["temp_min"]
    tmax = data["main"]["temp_max"]
    press = data["main"]["pressure"]
    hum = data["main"]["humidity"]
    sunrise = format_time(data["sys"]["sunrise"], data["timezone"])
    sunset = format_time(data["sys"]["sunset"], data["timezone"])
    wind = data["wind"]["speed"]

    table = Table(expand=True)
    table.add_column(f"🌆 {city}, {country}", justify="left", style="cyan")
    table.add_column("🌤", justify="right", style="magenta")

    table.add_row(f"{L['weather']}: {weather}", f"{L['temp']}: {temp:.1f}°C")
    table.add_row(f"{L['feels_like']}: {feels:.1f}°C", f"{L['humidity']}: {hum}%")
    table.add_row(f"{L['min']}: {tmin:.1f}°C", f"{L['max']}: {tmax:.1f}°C")
    table.add_row(f"{L['pressure']}: {press} hPa", f"{L['wind']}: {wind} m/s")
    table.add_row(f"🌅 {L['sunrise']}: {sunrise}", f"🌇 {L['sunset']}: {sunset}")

    updated_time = datetime.datetime.now().strftime("%H:%M:%S")
    footer = Text(f"{L['updated']}: {updated_time}", style="dim")

    theme_color = "white on black" if dark else "black on white"
    return Panel(table, title="🌍 Weather Info", subtitle=footer, style=theme_color)

def main():
    if len(sys.argv) < 2:
        console.print("[yellow]Sử dụng:[/yellow] python weather_cli.py 'Ho Chi Minh'")
        return

    city = sys.argv[1]
    lang = "vi"  # đổi "en" nếu muốn mặc định là tiếng Anh
    dark_mode = True
    refresh_interval = 300  # 5 phút = 300 giây

    with Live(console=console, refresh_per_second=1):
        while True:
            data = fetch_weather(city, lang)
            if data:
                panel = build_panel(data, lang=lang, dark=dark_mode)
                console.clear()
                console.print(panel)
            else:
                console.print("[red]Không thể lấy dữ liệu thời tiết.[/red]")

            time.sleep(refresh_interval)

if __name__ == "__main__":
    main()
