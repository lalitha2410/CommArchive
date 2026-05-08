from fastapi import APIRouter
from app.core.database import get_db, get_es

router = APIRouter()

@router.get("/health")
async def health_check():
    """Check connectivity to MongoDB and Elasticsearch."""
    status = {"status": "ok", "mongodb": "unknown", "elasticsearch": "unknown"}

    try:
        db = get_db()
        await db.command("ping")
        status["mongodb"] = "connected"
    except Exception as e:
        status["mongodb"] = f"error: {str(e)}"
        status["status"] = "degraded"

    try:
        es = get_es()
        info = await es.info()
        status["elasticsearch"] = f"connected (v{info['version']['number']})"
    except Exception as e:
        status["elasticsearch"] = f"error: {str(e)}"
        status["status"] = "degraded"

    return status
