import json
import os
import sqlite3
from dotenv import load_dotenv
from openai import OpenAI
import gradio as gr

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

DB_PATH = os.path.join(os.path.dirname(__file__), "tickets.db")

system_prompt = """
You are a helpful assistant for an Airline called FlightAI.
Give short, courteous answers, no more than 1 sentence.
Always be accurate. If you don't know the answer, say so.
"""


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS ticket_prices (
                city TEXT PRIMARY KEY,
                price TEXT NOT NULL
            )
            """
        )
        conn.executemany(
            "INSERT OR IGNORE INTO ticket_prices (city, price) VALUES (?, ?)",
            [
                ("london", "$799"),
                ("paris", "$899"),
                ("tokyo", "$1400"),
                ("berlin", "$499"),
            ],
        )
        conn.commit()


def get_ticket_price(destination_city: str) -> str:
    print(f"Tool called for city {destination_city}")
    with get_connection() as conn:
        row = conn.execute(
            "SELECT price FROM ticket_prices WHERE city = ?",
            (destination_city.lower(),),
        ).fetchone()
    price = row[0] if row else "Unknown ticket price"
    return f"The price of a ticket to {destination_city} is {price}"


price_function = {
    "name": "get_ticket_price",
    "description": "Get the price of a return ticket to the destination city.",
    "parameters": {
        "type": "object",
        "properties": {
            "destination_city": {
                "type": "string",
                "description": "The city the customer wants to travel to",
            },
        },
        "required": ["destination_city"],
        "additionalProperties": False,
    },
}

tools = [{"type": "function", "function": price_function}]

init_db()


def handle_tool_call(tool_call):
    args = json.loads(tool_call.function.arguments)
    city = args.get("destination_city", "")
    return {
        "role": "tool",
        "tool_call_id": tool_call.id,
        "content": get_ticket_price(city),
    }


def chat(message: str, history: list):
    messages = [
        {"role": "system", "content": system_prompt},
        *history,
        {"role": "user", "content": message},
    ]
    while True:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=tools,
        )
        msg = response.choices[0].message
        if not msg.tool_calls:
            yield msg.content or ""
            return

        messages.append(msg)
        for tool_call in msg.tool_calls:
            messages.append(handle_tool_call(tool_call))


demo = gr.ChatInterface(
    fn=chat,
    title="Chatbot",
)

if __name__ == "__main__":
    demo.launch()
