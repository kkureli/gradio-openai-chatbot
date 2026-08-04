# FlightAI Chatbot

A Gradio-based chatbot demo powered by OpenAI. It fetches flight ticket prices from a SQLite database via tool calling.

## Features

- Web interface built with Gradio `ChatInterface`
- OpenAI `gpt-4o-mini` model
- Function tool: `get_ticket_price`
- Simple SQLite storage (`tickets.db`) for ticket prices

## Requirements

- Python 3.10+
- OpenAI API key

## Setup

1. Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create a `.env` file:

```env
OPENAI_API_KEY=your_api_key_here
```

## Run

Run normally:

```bash
python main.py
```

Run with Gradio hot reload:

```bash
gradio main.py
```

By default, the app starts at `http://127.0.0.1:7860`.

## How It Works

1. The user sends a message.
2. `chat()` sends `system + history + user` messages to the model.
3. When a price lookup is needed, the model calls the `get_ticket_price` tool.
4. The tool reads the result from SQLite and sends it back as a `role: "tool"` message.
5. The model returns the final response to the user.

## Database

- File: `tickets.db`
- Table: `ticket_prices(city, price)`
- Seed data is inserted by `init_db()` in code.

## Notes

- `.env` and `*.db` files are ignored via `.gitignore`.
- Prices are currently static demo values.
