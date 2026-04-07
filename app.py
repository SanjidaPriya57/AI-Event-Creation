
from routes.events import events_bp
from flask import Flask
from flask_cors import CORS
from flask_pymongo import PyMongo
from extensions import db
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
CORS(app)

# app.config["MONGO_URI"] = os.getenv("MONGO_URI", "mongodb://localhost:27017/events_db")
# mongo = PyMongo(app)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///events.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

app.register_blueprint(events_bp, url_prefix="/api/events")

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True, port=8001)
