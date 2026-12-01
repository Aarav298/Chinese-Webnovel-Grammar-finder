import os
from pathlib import Path

from dotenv import load_dotenv
from pymongo import AsyncMongoClient

ENV_PATH = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(ENV_PATH)

def create_mongodb_client():
    uri = os.getenv("MONGODB_URI")

    if not uri:
        raise RuntimeError("MONGODB_URI is missing")

    return AsyncMongoClient(
        uri,
        serverSelectionTimeoutMS=5000
    )

def get_database_name():
    name = os.getenv("MONGODB_DATABASE")

    if not name:
        raise RuntimeError("MONGODB_DATABASE Is missing")

    return name