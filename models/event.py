from extensions import db
from datetime import datetime, timezone
import json


class Event(db.Model):
    __tablename__ = "events"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    date = db.Column(db.String(20),  default=None)
    time = db.Column(db.String(10),  default=None)
    location = db.Column(db.String(255), default=None)
    description = db.Column(db.Text,        default=None)
    _attendees = db.Column("attendees", db.Text, default="[]")
    assigned_to = db.Column(db.String(100), default=None)
    status = db.Column(db.String(20),  default="draft")
    source = db.Column(db.String(20),  default="ai")
    raw_text = db.Column(db.Text,        default=None)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc))

    @property
    def attendees(self):
        return json.loads(self._attendees or "[]")

    @attendees.setter
    def attendees(self, value):
        self._attendees = json.dumps(value or [])

    def to_dict(self):
        return {
            "id":          self.id,
            "title":       self.title,
            "date":        self.date,
            "time":        self.time,
            "location":    self.location,
            "description": self.description,
            "attendees":   self.attendees,
            "assigned_to": self.assigned_to,
            "status":      self.status,
            "source":      self.source,
            "created_at":  self.created_at.isoformat() if self.created_at else None,
            "updated_at":  self.updated_at.isoformat() if self.updated_at else None,
        }
