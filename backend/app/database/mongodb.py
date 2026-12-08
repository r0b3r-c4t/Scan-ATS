from pymongo import MongoClient
from gridfs import GridFS

from app.config.settings import settings


client = MongoClient(settings.mongodb_uri)
database = client[settings.mongodb_database]

grid_fs = GridFS(database)

candidates_collection = database["candidates"]
jobs_collection = database["jobs"]
analyses_collection = database["analyses"]