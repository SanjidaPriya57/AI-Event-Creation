from openai import OpenAI
import json
import os

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

SYSTEM_PROMPT = """You are an AI event extraction agent.

Your job is to read any text (emails, messages, notes, etc.) and extract all calendar events from it.

Always respond with ONLY a valid JSON array. No explanation, no markdown fences, no extra text.

Each event object must have exactly these fields:
- "title": string — name of the event
- "date": string — in YYYY-MM-DD format, or null if not mentioned
- "time": string — in HH:MM 24-hour format, or null if not mentioned
- "location": string — place, room, or link, or null if not mentioned
- "description": string — any extra context or notes, or null if none
- "attendees": array of strings — names of people involved, or empty array []

Rules:
- If multiple events are found, return ALL of them in the array
- If no events are found, return an empty array []
- Never guess or make up details not present in the text
- If a date is relative (e.g. "next Monday"), keep it as a human-readable string in the date field
"""


def extract_events_from_text(text: str) -> list:
    """
    Calls OpenAI to extract events from raw text.
    Returns a list of event dicts.
    """
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ],
        temperature=0,
    )

    raw = response.choices[0].message.content.strip()

    # Strip markdown fences if model accidentally adds them
    raw = raw.replace("```json", "").replace("```", "").strip()

    events = json.loads(raw)

    if not isinstance(events, list):
        raise ValueError("AI response was not a JSON array")

    return events
