import httpx


def year_from_wikidata(time):
    if time is None:
        return None
    return int(time[:5])


def fetch_entity(qid):
    response = httpx.get(
        "https://www.wikidata.org/w/api.php",
        params={
            "action": "wbgetentities",
            "ids": qid,
            "props": "labels|claims",
            "languages": "en",
            "format": "json",
        },
        headers={"User-Agent": "ANVAYA-student-project/0.1"},
        timeout=10,
    )
    response.raise_for_status()
    return response.json()["entities"][qid]

def to_event(entity):
    time = None
    claims = entity.get("claims", {}).get("P580")
    if claims:
        time = claims[0]["mainsnak"].get("datavalue", {}).get("value", {}).get("time")
    return {
        "title": entity["labels"]["en"]["value"],
        "year": year_from_wikidata(time),
    }