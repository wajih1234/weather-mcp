# Weather MCP

A small [Model Context Protocol](https://modelcontextprotocol.io) (MCP) server that gives an LLM weather tools, plus a chat client that uses Gemini to call them in natural language.

Everything runs for free: the weather data comes from [Open-Meteo](https://open-meteo.com) (no API key needed) and the client uses the Gemini API free tier.

## How it works

```
You  ->  client.py (Gemini + MCP client)  ->  server.py (MCP server)  ->  Open-Meteo API
```

1. The client connects to the MCP server and discovers its tools.
2. You ask a question in plain language.
3. Gemini decides which tool to call and with which arguments.
4. The server runs the tool, and Gemini writes the final answer from the result.

## Tools

| Tool | What it does |
|------|--------------|
| `find_city` | Finds a city and returns its country and coordinates |
| `get_current_weather` | Current temperature, humidity and wind for given coordinates |
| `get_forecast` | Daily min/max temperature and rain for the next days |
| `get_trip_weather` | Current weather + forecast for a city, by name |

## Setup

Requires Python 3.10+.

```bash
git clone https://github.com/your-username/weather-mcp.git
cd weather-mcp
python -m venv venv
venv\Scripts\activate        # Windows (PowerShell: .\venv\Scripts\Activate.ps1)
pip install -r requirements.txt
```

Create a `.env` file in the project folder with your Gemini key
(free from [Google AI Studio](https://aistudio.google.com/apikey)):

```
GEMINI_API_KEY=your_key_here
```

## Usage

**Chat with the assistant** (Gemini + MCP server):

```bash
python client.py
```

Example questions:
- `What's the weather in Nabeul?`
- `And in Sousse? Which one is warmer?`
- `Will it rain in Tunis in the next 3 days?`

**Test the server alone** with MCP Inspector:

```bash
npx @modelcontextprotocol/inspector python server.py
```

## Project structure

```
weather-mcp/
├── server.py          # MCP server with the weather tools
├── client.py          # Chat client: Gemini + MCP session
├── requirements.txt
└── .env               # your API key (not committed)
```

## Notes

- Built with the MCP Python SDK v2 (`MCPServer`).
- The Gemini SDK cannot deep-copy a live MCP session inside a chat object, so the client keeps the conversation history itself and passes the config as a dict.
- Forecast dates use the city's local time (`timezone=auto`).

## Ideas for next steps

- A `compare_cities` tool
- A tool that suggests the best days for a trip
- Tests and a demo GIF