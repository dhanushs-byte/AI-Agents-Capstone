
import asyncio
import json
import os

from dotenv import load_dotenv
from openai import AsyncOpenAI

from main import (
    execute_tool,
    tool_descriptions,
    MAX_ITERATIONS
)

load_dotenv()

client = AsyncOpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)

MODEL = os.getenv(
    "OPENROUTER_MODEL",
    "anthropic/claude-sonnet-5.5"
)

SYSTEM_PROMPT = """
You are a business sales assistant.

You can:
1. Retrieve monthly sales.
2. Search company information.
3. Perform calculations.
4. Draft emails.

Rules:
- Use tools when necessary.
- If a tool returns an error, understand it.
- Correct invalid arguments and retry.
- Never invent sales figures.
- Never claim an email was sent.
"""


async def run_error_recovery(goal: str):
    print("\n" + "=" * 60)
    print("ERROR RECOVERY AGENT")
    print("=" * 60)
    print("Goal:", goal)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": goal}
    ]

    retry_counts = {}

    for step in range(MAX_ITERATIONS):

        response = await client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=tool_descriptions,
        tool_choice="auto",
        max_tokens=1000
)

        message = response.choices[0].message
        messages.append(message.model_dump(exclude_none=True))

        if not message.tool_calls:
            print("\nFINAL ANSWER:")
            print(message.content)
            return message.content

        for tool_call in message.tool_calls:

            name = tool_call.function.name
            raw_arguments = tool_call.function.arguments

            print(f"\nSTEP {step + 1}")
            print("Tool:", name)
            print("Arguments:", raw_arguments)

            result = None

            try:
                arguments = json.loads(raw_arguments)

                if not isinstance(arguments, dict):
                    raise ValueError(
                        "Arguments must be a JSON object."
                    )

                result = execute_tool(name, arguments)

                print("Observation:", result)

            except Exception as error:

                retry_counts[name] = retry_counts.get(name, 0) + 1

                print("Observation: Error -", str(error))

                if retry_counts[name] > 2:
                    result = {
                        "error": str(error),
                        "status": "failed",
                        "message": "Maximum retries exceeded."
                    }
                    print("Maximum retries reached.")

                else:
                    result = {
                        "error": str(error),
                        "retry": retry_counts[name],
                        "message": "Correct the arguments and retry."
                    }

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result, default=str)
            })

    print("Maximum agent iterations reached.")
    return None


async def run_tests():

    scenarios = [
    "Call get_sales using the exact month argument Marchh. "
    "Do not correct the spelling before calling the tool.",

    "What were sales in February?",

    "Calculate 120 * 5.",

    "Try get_sales with month Smarch. "
    "If the tool returns an error, correct it to March and retry."
]

    for number, goal in enumerate(scenarios, 1):
        print(f"\n\nTEST SCENARIO {number}")
        await run_error_recovery(goal)


if __name__ == "__main__":
    asyncio.run(run_tests())
