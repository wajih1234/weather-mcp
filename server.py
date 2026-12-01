import httpx
from mcp.server import MCPServer

mcp = MCPServer("Weather", version="0.1.0")

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"


async def geocode(city: str) -> dict | None:
    """Helper: return the first matching place, or None."""
    async with httpx.AsyncClient() as client:
        response = await client.get(GEOCODING_URL, params={"name": city, "count": 1})
        data = response.json()

    if "results" not in data:
        return None
    return data["results"][0]


@mcp.tool()
async def find_city(city: str) -> str:
    """Find a city and return its name, country and coordinates."""
    place = await geocode(city)
    if place is None:
        return f"City '{city}' not found."

    return f"{place['name']}, {place['country']} (lat {place['latitude']}, lon {place['longitude']})"

WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


@mcp.tool()
async def get_current_weather(latitude: float, longitude: float) -> str:
    """Get the current weather for given coordinates."""
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
    }
    async with httpx.AsyncClient() as client:
        response = await client.get(WEATHER_URL, params=params)
        data = response.json()

    current = data["current"]
    return (
        f"Temperature: {current['temperature_2m']}°C, "
        f"humidity: {current['relative_humidity_2m']}%, "
        f"wind: {current['wind_speed_10m']} km/h"
    )

@mcp.tool()
async def get_forecast(latitude: float, longitude: float, days: int = 3) -> str:
    """Get the daily forecast (min/max temperature and rain) for the next days."""
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
        "forecast_days": days,
         "timezone": "auto",
    }
    async with httpx.AsyncClient() as client:
        response = await client.get(WEATHER_URL, params=params)
        data = response.json()

    daily = data["daily"]
    lines = []
    for i, date in enumerate(daily["time"]):
        lines.append(
            f"{date}: {daily['temperature_2m_min'][i]}°C to "
            f"{daily['temperature_2m_max'][i]}°C, "
            f"rain {daily['precipitation_sum'][i]} mm"
        )
    return "\n".join(lines)


@mcp.tool()
async def get_trip_weather(city: str, days: int = 3) -> str:
    """Get the current weather and the daily forecast for a city, by name."""
    place = await geocode(city)
    if place is None:
        return f"City '{city}' not found."

    params = {
        "latitude": place["latitude"],
        "longitude": place["longitude"],
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
        "forecast_days": days,
        "timezone": "auto",
    }
    async with httpx.AsyncClient() as client:
        response = await client.get(WEATHER_URL, params=params)
        data = response.json()

    current = data["current"]
    daily = data["daily"]

    lines = [
        f"{place['name']}, {place['country']}",
        f"Now: {current['temperature_2m']}°C, "
        f"humidity {current['relative_humidity_2m']}%, "
        f"wind {current['wind_speed_10m']} km/h",
        "Forecast:",
    ]
    for i, date in enumerate(daily["time"]):
        lines.append(
            f"{date}: {daily['temperature_2m_min'][i]}°C to "
            f"{daily['temperature_2m_max'][i]}°C, "
            f"rain {daily['precipitation_sum'][i]} mm"
        )
    return "\n".join(lines)


 
if __name__ == "__main__":
    mcp.run()

