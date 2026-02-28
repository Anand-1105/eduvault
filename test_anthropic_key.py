import asyncio
from anthropic import AsyncAnthropic
import os
from dotenv import load_dotenv

async def test_anthropic():
    load_dotenv(dotenv_path="backend/.env")
    key = os.getenv("ANTHROPIC_API_KEY")
    client = AsyncAnthropic(api_key=key)
    try:
        message = await client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=10,
            messages=[{"role": "user", "content": "Hello"}]
        )
        print(f"SUCCESS: {message.content[0].text}")
    except Exception as e:
        print(f"FAILURE: {e}")

if __name__ == "__main__":
    asyncio.run(test_anthropic())
