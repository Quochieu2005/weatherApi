import requests
from datetime import datetime
from colorama import Fore, Style, init

init(autoreset=True)

API_KEY = "70d1e92883f88c95ae4fe3f754a0927f"
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

# --- Hàm chuyển đổi ---
def kelvin_to_celsius(k):
    return k - 273.15

def format_time(ts, tz_offset):
    dt = datetime.utcfromtimestamp(ts + tz_offset)
    return dt.strftime("%H:%M:%S %d/%m/%Y")

# --- Hàm dịch và icon thời tiết ---
def translate_weather(desc):
    desc = desc.lower()
    mapping = {
        "clear": "Trời quang đãng ☀️",
        "clouds": "Có mây ☁️",
        "rain": "Mưa 🌧️",
        "drizzle": "Mưa phùn 💧",
        "thunderstorm": "Dông ⚡",
        "snow": "Tuyết ❄️",
        "mist": "Sương mù 🌫️",
        "haze": "Mờ sương 🌁"
    }
    for k, v in mapping.items():
        if k in desc:
            return v
    return desc

# --- Hàm lấy dữ liệu ---
def get_weather(city):
    params = {"q": city, "appid": API_KEY}
    r = requests.get(BASE_URL, params=params, timeout=10)
    r.raise_for_status()
    return r.json()

# --- Hàm hiển thị kết quả ---
def display_weather(data):
    name = data["name"]
    country = data["sys"]["country"]
    temp = kelvin_to_celsius(data["main"]["temp"])
    feels = kelvin_to_celsius(data["main"]["feels_like"])
    humidity = data["main"]["humidity"]
    pressure = data["main"]["pressure"]
    wind = data["wind"]["speed"]
    desc = data["weather"][0]["description"]
    tz = data["timezone"]
    local_time = format_time(data["dt"], tz)

    print(Fore.CYAN + f"\n🌤  THỜI TIẾT TẠI {name}, {country}")
    print(Fore.YELLOW + f"⏰  Giờ địa phương: {local_time}")
    print(Fore.GREEN + f"🌡  Nhiệt độ: {temp:.1f}°C  (Cảm giác: {feels:.1f}°C)")
    print(Fore.BLUE + f"💧  Độ ẩm: {humidity}%  |  Áp suất: {pressure} hPa")
    print(Fore.MAGENTA + f"💨  Gió: {wind} m/s")
    print(Fore.WHITE + f"🌈  Trạng thái: {translate_weather(desc)}")
    print(Style.RESET_ALL)

# --- Main ---
if __name__ == "__main__":
    print(Fore.LIGHTCYAN_EX + "=== ỨNG DỤNG DỰ BÁO THỜI TIẾT ===")
    city = input(Fore.WHITE + "Nhập tên thành phố: ").strip()
    try:
        data = get_weather(city)
        display_weather(data)
    except requests.exceptions.HTTPError as e:
        print(Fore.RED + "❌ Lỗi API:", e)
        try:
            print(e.response.json())
        except:
            pass
    except Exception as e:
        print(Fore.RED + "⚠️ Lỗi:", e)
