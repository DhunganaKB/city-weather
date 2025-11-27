# City Weather API - Google ADK Multi-Agent Application

A FastAPI application that uses the Google ADK (Agent Development Kit) Framework to fetch weather information for cities using a multi-agent architecture.

## Overview

This application demonstrates a multi-agent system built with Google ADK that:
1. **GeocodeAgent**: Resolves city names to geographic coordinates using the Open-Meteo Geocoding API
2. **WeatherAgent**: Fetches current weather data using the Open-Meteo Weather API
3. **WeatherSystem**: Orchestrates the two agents using `SequentialAgent`

## Architecture

- **Framework**: Google ADK (Agent Development Kit)
- **Web Framework**: FastAPI
- **Agent Pattern**: Sequential multi-agent system
- **APIs Used**:
  - Open-Meteo Geocoding API: `https://geocoding-api.open-meteo.com/v1/search`
  - Open-Meteo Weather API: `https://api.open-meteo.com/v1/forecast`

## Prerequisites

- Python 3.10+
- Google ADK package
- Conda environment (recommended): `adk-google`

## Installation

1. Clone the repository:
```bash
git clone https://github.com/DhunganaKB/city-weather.git
cd city-weather
```

2. Create and activate conda environment:
```bash
conda create -n adk-google python=3.10
conda activate adk-google
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Local Development

Run the application locally:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8080
```

Test the endpoint:
```bash
curl http://localhost:8080/weather/London
```

## API Endpoints

### GET /
Returns a welcome message.

### GET /weather/{city_name}
Fetches weather information for the specified city.

**Example Request:**
```bash
curl https://weather-agent-app-389542303873.us-central1.run.app/weather/London
```

**Example Response:**
```json
{
  "city": "London",
  "latitude": 51.50853,
  "longitude": -0.12574,
  "temperature": 13.6,
  "windspeed": 16.0,
  "weathercode": 3,
  "time": "2025-11-27T14:30"
}
```

## Deployment

### Google Cloud Run

The application is containerized and deployed to Google Cloud Run.

**Deploy using the provided script:**
```bash
./deploy.sh
```

**Manual deployment:**
```bash
gcloud run deploy weather-agent-app \
    --source . \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated
```

**Live Endpoint:**
- URL: `https://weather-agent-app-389542303873.us-central1.run.app`
- Region: `us-central1`
- Project: `long-arcadia-475313-s8`

## Project Structure

```
city-weather-auto/
├── app/
│   ├── __init__.py
│   ├── agents.py          # ADK agents implementation
│   └── main.py            # FastAPI application
├── Dockerfile             # Container configuration
├── requirements.txt       # Python dependencies
├── deploy.sh             # Deployment script
├── .gitignore
├── .env.example
└── README.md
```

## Google ADK Components Used

- `BaseAgent`: Base class for custom agents
- `SequentialAgent`: Orchestrates agents in sequence
- `InMemoryRunner`: Runs agents locally with in-memory services
- `InvocationContext`: Provides context for agent execution
- `Event`: Communication mechanism between agents

## License

MIT
