from datetime import datetime
from bson import ObjectId
from app.core.database import get_db, get_es
from app.models.log import LogCreate, LogUpdate, LogFilter

ES_INDEX = "comm_logs"

async def create_log(log: LogCreate) -> dict:
    db = get_db()
    doc = log.model_dump()
    doc["created_at"] = datetime.utcnow()
    doc["timestamp"] = doc.get("timestamp") or datetime.utcnow()
    doc["indexed"] = False

    result = await db["logs"].insert_one(doc)
    doc["_id"] = result.inserted_id

    # Index in Elasticsearch
    try:
        es = get_es()
        await es.index(
            index=ES_INDEX,
            id=str(result.inserted_id),
            document={
                "channel": doc["channel"],
                "sender": doc["sender"],
                "recipient": doc["recipient"],
                "subject": doc.get("subject", ""),
                "body": doc["body"],
                "timestamp": doc["timestamp"].isoformat(),
            }
        )
        await db["logs"].update_one(
            {"_id": result.inserted_id},
            {"$set": {"indexed": True}}
        )
        doc["indexed"] = True
    except Exception as e:
        print(f"⚠️ Elasticsearch indexing failed: {e}")

    doc["id"] = str(doc.pop("_id"))
    return doc


async def get_log(log_id: str) -> dict | None:
    db = get_db()
    doc = await db["logs"].find_one({"_id": ObjectId(log_id)})
    if doc:
        doc["id"] = str(doc.pop("_id"))
    return doc


async def get_logs(filters: LogFilter, page: int = 1, page_size: int = 10) -> dict:
    db = get_db()
    query = {}

    if filters.channel:
        query["channel"] = filters.channel
    if filters.sender:
        query["sender"] = {"$regex": filters.sender, "$options": "i"}
    if filters.recipient:
        query["recipient"] = {"$regex": filters.recipient, "$options": "i"}
    if filters.keyword:
        query["$or"] = [
            {"subject": {"$regex": filters.keyword, "$options": "i"}},
            {"body": {"$regex": filters.keyword, "$options": "i"}},
        ]
    if filters.date_from or filters.date_to:
        query["timestamp"] = {}
        if filters.date_from:
            query["timestamp"]["$gte"] = filters.date_from
        if filters.date_to:
            query["timestamp"]["$lte"] = filters.date_to

    total = await db["logs"].count_documents(query)
    skip = (page - 1) * page_size

    cursor = db["logs"].find(query).sort("timestamp", -1).skip(skip).limit(page_size)
    docs = []
    async for doc in cursor:
        doc["id"] = str(doc.pop("_id"))
        docs.append(doc)

    return {"total": total, "page": page, "page_size": page_size, "results": docs}


async def update_log(log_id: str, update: LogUpdate) -> dict | None:
    db = get_db()
    update_data = {k: v for k, v in update.model_dump().items() if v is not None}
    if not update_data:
        return await get_log(log_id)

    await db["logs"].update_one({"_id": ObjectId(log_id)}, {"$set": update_data})

    # Re-index in ES
    try:
        es = get_es()
        await es.update(index=ES_INDEX, id=log_id, doc=update_data)
    except Exception as e:
        print(f"⚠️ ES update failed: {e}")

    return await get_log(log_id)


async def delete_log(log_id: str) -> bool:
    db = get_db()
    result = await db["logs"].delete_one({"_id": ObjectId(log_id)})

    try:
        es = get_es()
        await es.delete(index=ES_INDEX, id=log_id, ignore=[404])
    except Exception as e:
        print(f"⚠️ ES delete failed: {e}")

    return result.deleted_count > 0


async def ensure_es_index():
    """Create ES index with mappings if it doesn't exist."""
    es = get_es()
    exists = await es.indices.exists(index=ES_INDEX)
    if not exists:
        await es.indices.create(
            index=ES_INDEX,
            mappings={
                "properties": {
                    "channel":   {"type": "keyword"},
                    "sender":    {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                    "recipient": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                    "subject":   {"type": "text"},
                    "body":      {"type": "text"},
                    "timestamp": {"type": "date"},
                }
            }
        )
        print(f"✅ Elasticsearch index '{ES_INDEX}' created")
