# app/__init__.py
from flask import Flask
from models.database import DatabaseManager

flask_app = Flask(__name__)

try:
    db = DatabaseManager()
except Exception:
    db = None
    print("⚠️  Dashboard lancé sans MongoDB")

from app import routes  # noqa
