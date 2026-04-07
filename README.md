# AI Event Extraction Backend
Python + Flask + OpenAI + MongoDB

## Project structure

```
event_backend_py/
├── app.py                  # Flask app entry point
├── routes/
│   └── events.py           # All event API endpoints
├── services/
│   └── ai_agent.py         # OpenAI agent for event extraction
├── .env.example
├── requirements.txt
└── README.md
```

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Copy and fill in your env file:
```bash
cp .env.example .env
```

3. Run:
```bash
python app.py
```

---

## API Endpoints

### POST /api/events/extract
Paste any text → AI extracts events → saves as drafts → returns JSON

**Request:**
```json
{ "text": "Team standup Monday 9am Room 3A. Product review Friday April 11 at 2pm on Zoom." }
```

**Response:**
```json
{
  "success": true,
  "count": 2,
  "events": [
    {
      "_id": "663abc...",
      "title": "Team standup",
      "date": null,
      "time": "09:00",
      "location": "Room 3A",
      "description": "Recurring every Monday",
      "attendees": [],
      "assigned_to": null,
      "status": "draft",
      "source": "ai"
    },
    ...
  ]
}
```

### GET /api/events
Get all events. Filter with query params:
- `?status=draft` or `?status=sent`
- `?source=ai` or `?source=manual`

### PATCH /api/events/<id>/assign
Assign a draft to a person.
```json
{ "assigned_to": "Alice" }
```

### PATCH /api/events/<id>/send
Mark event as sent.

### DELETE /api/events/<id>
Delete an event.

---

## Test with curl

```bash
curl -X POST http://localhost:5000/api/events/extract \
  -H "Content-Type: application/json" \
  -d '{"text": "Meeting with John on Friday at 3pm in the boardroom."}'
```
