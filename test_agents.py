from app.agents import WeatherSystem
import json

ws = WeatherSystem()
result = ws.get_weather_for_city("Paris")
print(json.dumps(result, indent=2))
