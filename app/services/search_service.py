from app.core.database import get_es

ES_INDEX = "comm_logs"

async def fulltext_search(
    query: str,
    channel: str = None,
    sender: str = None,
    page: int = 1,
    page_size: int = 10
) -> dict:
    es = get_es()

    must = [
        {
            "multi_match": {
                "query": query,
                "fields": ["subject^2", "body", "sender", "recipient"],
                "fuzziness": "AUTO"
            }
        }
    ]

    filters = []
    if channel:
        filters.append({"term": {"channel": channel}})
    if sender:
        filters.append({"match": {"sender": sender}})

    es_query = {
        "bool": {
            "must": must,
            "filter": filters
        }
    }

    from_ = (page - 1) * page_size
    response = await es.search(
        index=ES_INDEX,
        query=es_query,
        from_=from_,
        size=page_size,
        highlight={
            "fields": {
                "body":    {"fragment_size": 150, "number_of_fragments": 1},
                "subject": {"fragment_size": 100, "number_of_fragments": 1},
            }
        }
    )

    hits = response["hits"]
    total = hits["total"]["value"]
    results = []

    for hit in hits["hits"]:
        item = hit["_source"]
        item["id"] = hit["_id"]
        item["score"] = hit["_score"]
        item["highlight"] = hit.get("highlight", {})
        results.append(item)

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "query": query,
        "results": results
    }
