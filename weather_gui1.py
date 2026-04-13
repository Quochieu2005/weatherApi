import requests
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from io import BytesIO
from datetime import datetime

API_KEY = "70d1e92883f88c95ae4fe3f754a0927f"
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"

REFRESH_INTERVAL = 300000  # 300.000 ms = 5 phút
LANG = "vi"  # Ngôn ngữ mặc định: vi (hoặc "en")

def kelvin_to_celsius(k):
    return k - 273.15

def format_time(ts, tz):
    local = datetime.utcfromtimestamp(ts + tz)
    return local.strftime("%H:%M:%S")

def get_weather(city):
    params = {"q": city, "appid": API_KEY, "lang": LANG}
    r = requests.get(BASE_URL, params=params, timeout=10)
    r.raise_for_status()
    return r.json()

def translate_label(en_text):
    if LANG == "en":
        return en_text
    dictionary = {
        "Temperature": "Nhiệt độ",
        "Feels like": "Cảm giác như",
        "Min": "Thấp nhất",
        "Max": "Cao nhất",
        "Pressure": "Áp suất",
        "Humidity": "Độ ẩm",
        "Wind": "Gió",
        "Sunrise": "Mặt trời mọc",
        "Sunset": "Mặt trời lặn",
        "Weather": "Trạng thái thời tiết",
    }
    return dictionary.get(en_text, en_text)

def show_weather():
    city = city_entry.get().strip()
    if not city:
        messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập tên thành phố!")
        return

    try:
        data = get_weather(city)
        name = data["name"]
        country = data["sys"]["country"]
        temp = kelvin_to_celsius(data["main"]["temp"])
        feels = kelvin_to_celsius(data["main"]["feels_like"])
        tmin = kelvin_to_celsius(data["main"]["temp_min"])
        tmax = kelvin_to_celsius(data["main"]["temp_max"])
        pressure = data["main"]["pressure"]
        humidity = data["main"]["humidity"]
        wind = data["wind"]["speed"]
        desc = data["weather"][0]["description"].capitalize()
        icon_code = data["weather"][0]["icon"]
        tz = data["timezone"]
        sunrise = format_time(data["sys"]["sunrise"], tz)
        sunset = format_time(data["sys"]["sunset"], tz)

        result_label.config(
            text=(
                f"{name}, {country}\n"
                f"{translate_label('Temperature')}: {temp:.1f}°C ({translate_label('Feels like')}: {feels:.1f}°C)\n"
                f"{translate_label('Min')}: {tmin:.1f}°C | {translate_label('Max')}: {tmax:.1f}°C\n"
                f"{translate_label('Pressure')}: {pressure} hPa | {translate_label('Humidity')}: {humidity}%\n"
                f"{translate_label('Wind')}: {wind} m/s\n"
                f"{translate_label('Sunrise')}: {sunrise} | {translate_label('Sunset')}: {sunset}\n"
                f"{translate_label('Weather')}: {desc}"
            )
        )

        # Hiển thị icon
        icon_url = f"http://openweathermap.org/img/wn/{icon_code}@2x.png"
        icon_data = requests.get(icon_url).content
        icon_img = Image.open(BytesIO(icon_data))
        icon_photo = ImageTk.PhotoImage(icon_img)
        weather_icon.config(image=icon_photo)
        weather_icon.image = icon_photo

        # Tự động refresh
        root.after(REFRESH_INTERVAL, show_weather)

    except requests.exceptions.HTTPError:
        messagebox.showerror("Lỗi", "Không tìm thấy thành phố hoặc API Key sai.")
    except Exception as e:
        messagebox.showerror("Lỗi", f"Lỗi không xác định:\n{e}")

def toggle_language():
    global LANG
    LANG = "en" if LANG == "vi" else "vi"
    lang_btn.config(text="🇻🇳 Tiếng Việt" if LANG == "en" else "🇬🇧 English")
    show_weather()

# --- GIAO DIỆN (Dark Mode) ---
root = tk.Tk()
root.title("🌙 Weather App Pro")
root.geometry("420x500")
root.resizable(False, False)

bg_color = "#121212"
fg_color = "#E0E0E0"
accent = "#00BCD4"

root.configure(bg=bg_color)

title_label = tk.Label(root, text="🌤️ Weather App 🌤️", font=("Arial", 18, "bold"), bg=bg_color, fg=accent)
title_label.pack(pady=15)

city_entry = tk.Entry(root, font=("Arial", 14), justify="center", width=25, bg="#333", fg=fg_color, insertbackground=fg_color)
city_entry.pack(pady=10)
city_entry.insert(0, "Ho Chi Minh")

btn_frame = tk.Frame(root, bg=bg_color)
btn_frame.pack(pady=5)

search_btn = tk.Button(btn_frame, text="🔍 Xem thời tiết", font=("Arial", 12, "bold"),
                       bg=accent, fg="black", command=show_weather)
search_btn.grid(row=0, column=0, padx=5)

lang_btn = tk.Button(btn_frame, text="🇬🇧 English", font=("Arial", 12, "bold"),
                     bg="#424242", fg=fg_color, command=toggle_language)
lang_btn.grid(row=0, column=1, padx=5)

weather_icon = tk.Label(root, bg=bg_color)
weather_icon.pack(pady=5)

result_label = tk.Label(root, text="", font=("Arial", 12), bg=bg_color, fg=fg_color, justify="center")
result_label.pack(pady=10)

footer = tk.Label(root, text="Tự động cập nhật mỗi 5 phút ⏱️", font=("Arial", 9), bg=bg_color, fg="#888")
footer.pack(side="bottom", pady=10)

root.mainloop()
