import json
import requests
from typing import AsyncGenerator
from google.adk.agents import BaseAgent, SequentialAgent, InvocationContext
from google.adk.events import Event
from google.genai import types

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

class GeocodeAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="GeocodeAgent")

    async def run_async(self, parent_context: InvocationContext) -> AsyncGenerator[Event, None]:
        # Extract city name from the incoming content
        city_name = parent_context.user_content
        if isinstance(city_name, types.Content):
            city_name = city_name.parts[0].text if city_name.parts else ""
        elif not isinstance(city_name, str):
            city_name = str(city_name)

        print(f"[GeocodeAgent] Resolving city: {city_name}")
        params = {"name": city_name, "count": 1, "language": "en", "format": "json"}
        try:
            resp = requests.get(GEOCODING_URL, params=params)
            resp.raise_for_status()
            data = resp.json()
            if not data.get("results"):
                yield Event(
                    content=types.Content(parts=[types.Part(text=json.dumps({"error": f"City '{city_name}' not found"}))]),
                    author="GeocodeAgent"
                )
                return
            result = data["results"][0]
            coord = {"city": result["name"], "latitude": result["latitude"], "longitude": result["longitude"]}
            # Store coordinates in session state for the next agent
            if parent_context.session:
                parent_context.session.state["coordinates"] = coord
            
            yield Event(
                content=types.Content(parts=[types.Part(text=json.dumps(coord))]),
                author="GeocodeAgent"
            )
        except Exception as e:
            yield Event(
                content=types.Content(parts=[types.Part(text=json.dumps({"error": str(e)}))]),
                author="GeocodeAgent"
            )

class WeatherAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="WeatherAgent")

    async def run_async(self, parent_context: InvocationContext) -> AsyncGenerator[Event, None]:
        # Try to get coordinates from session state first
        data = {}
        if parent_context.session and "coordinates" in parent_context.session.state:
            data = parent_context.session.state["coordinates"]
        else:
            # Fallback to parsing user_content (legacy/direct usage)
            content = parent_context.user_content
            if isinstance(content, types.Content):
                content = content.parts[0].text if content.parts else ""
            if isinstance(content, str):
                try:
                    data = json.loads(content)
                except Exception:
                    pass
        
        if not data or "error" in data:
            yield Event(
                content=types.Content(parts=[types.Part(text=json.dumps(data or {"error": "No coordinates found"}))]),
                author="WeatherAgent"
            )
            return
        print(f"[WeatherAgent] Fetching weather for {data.get('city')}")
        params = {
            "latitude": data.get("latitude"),
            "longitude": data.get("longitude"),
            "current_weather": "true",
        }
        try:
            resp = requests.get(WEATHER_URL, params=params)
            resp.raise_for_status()
            weather = resp.json().get("current_weather", {})
            result = {
                "city": data.get("city"),
                "latitude": data.get("latitude"),
                "longitude": data.get("longitude"),
                "temperature": weather.get("temperature"),
                "windspeed": weather.get("windspeed"),
                "weathercode": weather.get("weathercode"),
                "time": weather.get("time"),
            }
            yield Event(
                content=types.Content(parts=[types.Part(text=json.dumps(result))]),
                author="WeatherAgent"
            )
        except Exception as e:
            yield Event(
                content=types.Content(parts=[types.Part(text=json.dumps({"error": str(e)}))]),
                author="WeatherAgent"
            )

# Sequential agent that composes the two steps
WeatherSystem = SequentialAgent(name="WeatherSystem", sub_agents=[GeocodeAgent(), WeatherAgent()])
