from flask import Flask
from flask_cors import CORS
from flask_pymongo import PyMongo
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
CORS(app)

app.config["MONGO_URI"] = os.getenv("MONGO_URI", "mongodb://localhost:27017/events_db")
mongo = PyMongo(app)

from routes.events import events_bp
app.register_blueprint(events_bp, url_prefix="/api/events")

if __name__ == "__main__":
    app.run(debug=True, port=5000)
