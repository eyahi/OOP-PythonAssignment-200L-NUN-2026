import tkinter as tk
import requests

class WeatherApp:
    def __init__(self, root):
        
        self.root = root
        self.root.title("Desktop Weather App")
        
        
        self.api_key = "ec216f4487230c7f33b6a7a4e0896ac2" # YOUR API KEY from Openweathermap
        
        
        self.title_label = tk.Label(root, text="Weather Scraper", font=("Arial", 16, "bold"))
        self.title_label.pack(pady=10)
        
        self.instruction_label = tk.Label(root, text="Enter City Name:", font=("Arial", 10))
        self.instruction_label.pack(pady=2)
        
        
        self.city_input = tk.Entry(root, font=("Arial", 12), width=20)
        self.city_input.pack(pady=5)
        
        
        self.search_btn = tk.Button(root, text="Get Weather", command=self.fetch_weather, bg="#4CAF50", fg="white", font=("Arial", 10, "bold"))
        self.search_btn.pack(pady=10)
        
        
        self.result_label = tk.Label(root, text="", font=("Arial", 12), justify="left")
        self.result_label.pack(pady=15)

    def fetch_weather(self):
        """This function handles the backend API request logic"""
        city = self.city_input.get().strip()
        
        if not city:
            self.result_label.config(text="Please enter a city name.", fg="red")
            return
            
        
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={self.api_key}&units=metric"
        
        try:
            response = requests.get(url)
            
            
            if response.status_code == 200:
                data = response.json()
                temp = data['main']['temp']
                desc = data['weather'][0]['description']
                humidity = data['main']['humidity']
                
                
                weather_report = f"City: {city.capitalize()}\nTemperature: {temp}°C\nCondition: {desc.capitalize()}\nHumidity: {humidity}%"
                self.result_label.config(text=weather_report, fg="black")
            else:
                self.result_label.config(text="City not found or invalid API key.", fg="red")
                
        except requests.exceptions.ConnectionError:
            self.result_label.config(text="Error: No internet connection.", fg="red")


if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("350x300")
    app = WeatherApp(root)
    root.mainloop() 
