# from flask import Blueprint, request, jsonify
# from app import mongo
# from services.ai_agent import extract_events_from_text
# from bson import ObjectId
# from datetime import datetime, timezone
# import json

# events_bp = Blueprint("events", __name__)


# def serialize(doc):
#     """Convert MongoDB document to JSON-serializable dict."""
#     doc["_id"] = str(doc["_id"])
#     return doc


# # ─────────────────────────────────────────────────────────────
# # POST /api/events/extract
# # Paste text → OpenAI extracts events → save drafts → return JSON
# # ─────────────────────────────────────────────────────────────
# @events_bp.route("/extract", methods=["POST"])
# def extract_events():
#     data = request.get_json()

#     if not data or not data.get("text", "").strip():
#         return jsonify({"success": False, "error": "Missing 'text' field"}), 400

#     raw_text = data["text"].strip()

#     try:
#         extracted = extract_events_from_text(raw_text)

#         if not extracted:
#             return jsonify({
#                 "success": True,
#                 "count": 0,
#                 "events": [],
#                 "message": "No events found in the provided text"
#             })

#         # Build documents to insert
#         now = datetime.now(timezone.utc)
#         docs = [
#             {
#                 "title": e.get("title", "Untitled"),
#                 "date": e.get("date"),
#                 "time": e.get("time"),
#                 "location": e.get("location"),
#                 "description": e.get("description"),
#                 "attendees": e.get("attendees", []),
#                 "assigned_to": None,
#                 "status": "draft",
#                 "source": "ai",
#                 "raw_text": raw_text,
#                 "created_at": now,
#                 "updated_at": now,
#             }
#             for e in extracted
#         ]

#         result = mongo.db.events.insert_many(docs)

#         # Fetch saved docs to return with _id
#         saved = list(mongo.db.events.find({"_id": {"$in": result.inserted_ids}}))
#         saved = [serialize(d) for d in saved]

#         return jsonify({"success": True, "count": len(saved), "events": saved}), 201

#     except (json.JSONDecodeError, ValueError) as e:
#         return jsonify({"success": False, "error": "AI returned invalid JSON", "detail": str(e)}), 500
#     except Exception as e:
#         return jsonify({"success": False, "error": str(e)}), 500


# # ─────────────────────────────────────────────────────────────
# # GET /api/events
# # Get all drafts — optional ?status=draft|sent  ?source=ai|manual
# # ─────────────────────────────────────────────────────────────
# @events_bp.route("/", methods=["GET"])
# def get_events():
#     try:
#         query = {}
#         if request.args.get("status"):
#             query["status"] = request.args.get("status")
#         if request.args.get("source"):
#             query["source"] = request.args.get("source")

#         events = list(mongo.db.events.find(query).sort("created_at", -1))
#         events = [serialize(e) for e in events]

#         return jsonify({"success": True, "count": len(events), "events": events})
#     except Exception as e:
#         return jsonify({"success": False, "error": str(e)}), 500


# # ─────────────────────────────────────────────────────────────
# # PATCH /api/events/<id>/assign
# # Assign an event draft to a person
# # Body: { "assigned_to": "Alice" }
# # ─────────────────────────────────────────────────────────────
# @events_bp.route("/<id>/assign", methods=["PATCH"])
# def assign_event(id):
#     data = request.get_json()
#     assigned_to = data.get("assigned_to") if data else None

#     if not assigned_to:
#         return jsonify({"success": False, "error": "Missing 'assigned_to' field"}), 400

#     try:
#         result = mongo.db.events.find_one_and_update(
#             {"_id": ObjectId(id)},
#             {"$set": {"assigned_to": assigned_to, "updated_at": datetime.now(timezone.utc)}},
#             return_document=True,
#         )
#         if not result:
#             return jsonify({"success": False, "error": "Event not found"}), 404

#         return jsonify({"success": True, "event": serialize(result)})
#     except Exception as e:
#         return jsonify({"success": False, "error": str(e)}), 500


# # ─────────────────────────────────────────────────────────────
# # PATCH /api/events/<id>/send
# # Mark a draft as sent
# # ─────────────────────────────────────────────────────────────
# @events_bp.route("/<id>/send", methods=["PATCH"])
# def send_event(id):
#     try:
#         result = mongo.db.events.find_one_and_update(
#             {"_id": ObjectId(id)},
#             {"$set": {"status": "sent", "updated_at": datetime.now(timezone.utc)}},
#             return_document=True,
#         )
#         if not result:
#             return jsonify({"success": False, "error": "Event not found"}), 404

#         return jsonify({"success": True, "event": serialize(result)})
#     except Exception as e:
#         return jsonify({"success": False, "error": str(e)}), 500


# # ─────────────────────────────────────────────────────────────
# # DELETE /api/events/<id>
# # Delete an event draft
# # ─────────────────────────────────────────────────────────────
# @events_bp.route("/<id>", methods=["DELETE"])
# def delete_event(id):
#     try:
#         result = mongo.db.events.find_one_and_delete({"_id": ObjectId(id)})
#         if not result:
#             return jsonify({"success": False, "error": "Event not found"}), 404

#         return jsonify({"success": True, "message": "Event deleted"})
#     except Exception as e:
#         return jsonify({"success": False, "error": str(e)}), 500

from flask import Blueprint, request, jsonify
from extensions import db
from models.event import Event
from services.ai_agent import extract_events_from_text
from datetime import datetime, timezone
import json

events_bp = Blueprint("events", __name__)


# ─────────────────────────────────────────────────────────────
# POST /api/events/extract
# ─────────────────────────────────────────────────────────────
@events_bp.route("/extract", methods=["POST"])
def extract_events():
    data = request.get_json()

    if not data or not data.get("text", "").strip():
        return jsonify({"success": False, "error": "Missing 'text' field"}), 400

    raw_text = data["text"].strip()

    try:
        extracted = extract_events_from_text(raw_text)

        if not extracted:
            return jsonify({
                "success": True,
                "count": 0,
                "events": [],
                "message": "No events found in the provided text"
            })

        saved = []
        for e in extracted:
            event = Event(
                title=e.get("title", "Untitled"),
                date=e.get("date"),
                time=e.get("time"),
                location=e.get("location"),
                description=e.get("description"),
                assigned_to=None,
                status="draft",
                source="ai",
                raw_text=raw_text,
            )
            event.attendees = e.get("attendees", [])
            db.session.add(event)
            saved.append(event)

        db.session.commit()

        return jsonify({
            "success": True,
            "count": len(saved),
            "events": [e.to_dict() for e in saved]
        }), 201

    except (json.JSONDecodeError, ValueError) as e:
        return jsonify({"success": False, "error": "AI returned invalid JSON", "detail": str(e)}), 500
    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "error": str(e)}), 500


# ─────────────────────────────────────────────────────────────
# GET /api/events
# ─────────────────────────────────────────────────────────────
@events_bp.route("/", methods=["GET"])
def get_events():
    try:
        query = Event.query

        if request.args.get("status"):
            query = query.filter_by(status=request.args.get("status"))
        if request.args.get("source"):
            query = query.filter_by(source=request.args.get("source"))

        events = query.order_by(Event.created_at.desc()).all()

        return jsonify({
            "success": True,
            "count": len(events),
            "events": [e.to_dict() for e in events]
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# ─────────────────────────────────────────────────────────────
# PATCH /api/events/<id>/assign
# ─────────────────────────────────────────────────────────────
@events_bp.route("/<int:id>/assign", methods=["PATCH"])
def assign_event(id):
    data = request.get_json()
    assigned_to = data.get("assigned_to") if data else None

    if not assigned_to:
        return jsonify({"success": False, "error": "Missing 'assigned_to' field"}), 400

    try:
        event = db.session.get(Event, id)
        if not event:
            return jsonify({"success": False, "error": "Event not found"}), 404

        event.assigned_to = assigned_to
        event.updated_at = datetime.now(timezone.utc)
        db.session.commit()

        return jsonify({"success": True, "event": event.to_dict()})
    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "error": str(e)}), 500


# ─────────────────────────────────────────────────────────────
# PATCH /api/events/<id>/send
# ─────────────────────────────────────────────────────────────
@events_bp.route("/<int:id>/send", methods=["PATCH"])
def send_event(id):
    try:
        event = db.session.get(Event, id)
        if not event:
            return jsonify({"success": False, "error": "Event not found"}), 404

        event.status = "sent"
        event.updated_at = datetime.now(timezone.utc)
        db.session.commit()

        return jsonify({"success": True, "event": event.to_dict()})
    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "error": str(e)}), 500


# ─────────────────────────────────────────────────────────────
# DELETE /api/events/<id>
# ─────────────────────────────────────────────────────────────
@events_bp.route("/<int:id>", methods=["DELETE"])
def delete_event(id):
    try:
        event = db.session.get(Event, id)
        if not event:
            return jsonify({"success": False, "error": "Event not found"}), 404

        db.session.delete(event)
        db.session.commit()

        return jsonify({"success": True, "message": "Event deleted"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "error": str(e)}), 500
