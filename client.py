import asyncio
import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()
gemini = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
server_params = StdioServerParameters(command=sys.executable, args=["server.py"])


async def main():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            history = []

            print("Weather assistant ready. Type 'quit' to exit.")
            while True:
                question = input("\nYou: ")
                if question.strip().lower() in ("quit", "exit"):
                    break

                history.append(
                    types.Content(role="user", parts=[types.Part(text=question)])
                )
                response = await gemini.aio.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=history,
                    config={"tools": [session]},
                )
                history.append(
                    types.Content(role="model", parts=[types.Part(text=response.text)])
                )
                print("Assistant:", response.text)


asyncio.run(main())