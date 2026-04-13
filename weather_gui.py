import requests
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

API_KEY = "70d1e92883f88c95ae4fe3f754a0927f"
BASE_CURRENT = "https://api.openweathermap.org/data/2.5/weather"
BASE_FORECAST = "https://api.openweathermap.org/data/2.5/forecast"

def kelvin_to_celsius(k):
    return k - 273.15

def format_time(ts, tz_offset):
    dt = datetime.utcfromtimestamp(ts + tz_offset)
    return dt.strftime("%Y-%m-%d %H:%M")

def fetch_weather(city):
    try:
        cur = requests.get(BASE_CURRENT, params={"q": city, "appid": API_KEY}, timeout=10)
        cur.raise_for_status()
        f = requests.get(BASE_FORECAST, params={"q": city, "appid": API_KEY}, timeout=10)
        f.raise_for_status()
        return cur.json(), f.json()
    except Exception as e:
        raise

class WeatherApp:
    def __init__(self, root):
        self.root = root
        root.title("Weather App - Python")
        root.geometry("700x450")
        frm = ttk.Frame(root, padding=10)
        frm.pack(fill="both", expand=True)

        top = ttk.Frame(frm)
        top.pack(fill="x", pady=5)

        ttk.Label(top, text="Thành phố:").pack(side="left")
        self.city_var = tk.StringVar(value="Ho Chi Minh")
        self.entry = ttk.Entry(top, textvariable=self.city_var, width=30)
        self.entry.pack(side="left", padx=5)
        self.btn = ttk.Button(top, text="Lấy thời tiết", command=self.on_get)
        self.btn.pack(side="left")

        # Current weather
        self.current_text = tk.Text(frm, height=6, wrap="word")
        self.current_text.pack(fill="x", pady=8)

        # Forecast list
        lbl = ttk.Label(frm, text="Dự báo (nhóm theo ngày):")
        lbl.pack(anchor="w")
        self.forecast_box = tk.Text(frm, height=12, wrap="word")
        self.forecast_box.pack(fill="both", expand=True)

    def on_get(self):
        city = self.city_var.get().strip()
        if not city:
            messagebox.showinfo("Lỗi", "Vui lòng nhập tên thành phố")
            return
        self.btn.config(state="disabled")
        self.current_text.delete("1.0", tk.END)
        self.forecast_box.delete("1.0", tk.END)
        try:
            cur, f = fetch_weather(city)
            self.show_current(cur)
            self.show_forecast(f)
        except requests.HTTPError as e:
            messagebox.showerror("API error", f"Lỗi gọi API: {e}")
        except Exception as e:
            messagebox.showerror("Lỗi", str(e))
        finally:
            self.btn.config(state="normal")

    def show_current(self, data):
        name = data.get("name", "")
        country = data.get("sys",{}).get("country","")
        tz = data.get("timezone", 0)
        main = data.get("main",{})
        weather = data.get("weather",[{}])[0]
        wind = data.get("wind",{})
        s = (f"{name}, {country}\n"
             f"Nhiệt độ: {kelvin_to_celsius(main.get('temp',0)):.1f}°C (feels: {kelvin_to_celsius(main.get('feels_like',0)):.1f}°C)\n"
             f"Trạng thái: {weather.get('main','')} - {weather.get('description','')}\n"
             f"Độ ẩm: {main.get('humidity','')}%  Áp suất: {main.get('pressure','')} hPa\n"
             f"Gió: {wind.get('speed','')} m/s\n")
        self.current_text.insert(tk.END, s)

    def show_forecast(self, data):
        city = data.get("city",{})
        tz = city.get("timezone", 0)
        forecasts = data.get("list", [])
        by_day = {}
        for it in forecasts:
            date_only = it.get("dt_txt").split()[0]
            by_day.setdefault(date_only, []).append(it)

        for date, items in list(by_day.items())[:5]:
            self.forecast_box.insert(tk.END, f"--- {date} ---\n")
            for it in items:
                t = it.get("dt")
                desc = it.get("weather",[{}])[0].get("description","")
                temp = kelvin_to_celsius(it.get("main",{}).get("temp",0))
                pop = it.get("pop", 0)
                self.forecast_box.insert(tk.END, f" {format_time(t, tz)} | {temp:.1f}°C | {desc} | rain {pop*100:.0f}%\n")
            self.forecast_box.insert(tk.END, "\n")

if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherApp(root)
    root.mainloop()
