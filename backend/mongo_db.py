import os
from flask_pymongo import PyMongo

mongo = PyMongo()

def init_db(app):
    app.config["MONGO_URI"] = os.getenv("MONGO_URI")
    mongo.init_app(app)

def get_reports():
    return mongo.db.reports

def get_users():
    return mongo.db.users

MONGO_URI = os.getenv("MONGO_URI")

if not MONGO_URI:
    raise ValueError("❌ MONGO_URI not set. Please configure environment variable.")

app.config["MONGO_URI"] = MONGO_URI
mongo = PyMongo(app)

