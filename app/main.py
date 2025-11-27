from fastapi import FastAPI, HTTPException
from app.agents import WeatherSystem
from pydantic import BaseModel
from google.adk.runners import InMemoryRunner
from google.genai import types
import json

app = FastAPI(title="Multi-Agent Weather App")

# Initialize InMemoryRunner with the ADK SequentialAgent and a custom app name
runner = InMemoryRunner(agent=WeatherSystem, app_name="weather_app")

# Create a session for the runner using the sync method
runner.session_service.create_session_sync(app_name="weather_app", user_id="user1", session_id="session1")

class WeatherRequest(BaseModel):
    city: str

@app.get("/")
def read_root():
    return {"message": "Welcome to the Multi-Agent Weather API. Use /weather/{city_name} to get weather."}

@app.get("/weather/{city_name}")
def get_weather(city_name: str):
    # Prepare the input as a Content object expected by ADK agents
    content = types.Content(role="user", parts=[types.Part(text=city_name)])
    # Run the sequential agent via the runner
    events = runner.run(user_id="user1", session_id="session1", new_message=content)
    final_result = None
    for event in events:
        # Extract text from Content object
        print(event)
        text_content = ""
        if event.content and event.content.parts:
            text_content = event.content.parts[0].text
        
        try:
            data = json.loads(text_content)
        except Exception:
            continue
            
        # We want the result from WeatherAgent
        if event.author == "WeatherAgent":
            final_result = data
        # If there's an error from any agent, we might want to return it
        if "error" in data:
            raise HTTPException(status_code=404, detail=data["error"])

    if final_result:
        return final_result
    raise HTTPException(status_code=500, detail="No weather data returned")
