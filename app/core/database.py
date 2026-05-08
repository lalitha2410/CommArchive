import os
from motor.motor_asyncio import AsyncIOMotorClient
from elasticsearch import AsyncElasticsearch

MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017")
ELASTIC_URL = os.getenv("ELASTIC_URL", "http://localhost:9200")
DB_NAME = "commarchive"

class Database:
    client: AsyncIOMotorClient = None
    es: AsyncElasticsearch = None

db = Database()

async def connect_db():
    db.client = AsyncIOMotorClient(MONGO_URL)
    db.es = AsyncElasticsearch([ELASTIC_URL])
    print("✅ Connected to MongoDB and Elasticsearch")

async def disconnect_db():
    if db.client:
        db.client.close()
    if db.es:
        await db.es.close()
    print("🔌 Disconnected from databases")

def get_db():
    return db.client[DB_NAME]

def get_es():
    return db.es
