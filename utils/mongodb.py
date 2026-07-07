from pymongo import MongoClient
from django.conf import settings

_client = None

def get_db():
    """Returns the MongoDB database instance."""
    global _client
    if _client is None:
        _client = MongoClient(settings.MONGODB_URI)
    return _client[settings.MONGODB_NAME]

def get_collection(name: str):
    """Returns a specific MongoDB collection."""
    return get_db()[name]