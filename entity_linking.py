import requests
from urllib.parse import quote

WIKIDATA_PREFIX = "http://www.wikidata.org/entity/"
LOCAL_PREFIX = "http://knowledgeGPT.uc/"

HEADERS = {
    "User-Agent": "YourOwnChatGPT/1.0 (bruno@example.org)"
}

def search_wikidata_entity(label, language="en", limit=1):
    url = "https://www.wikidata.org/w/api.php"
    params = {
        "action": "wbsearchentities",
        "format": "json",
        "language": language,
        "search": label,
        "limit": limit
    }

    try:
        response = requests.get(url, params=params, headers=HEADERS, timeout=10)
        if response.status_code != 200:
            return None
        data = response.json()
        if "search" in data and data["search"]:
            return WIKIDATA_PREFIX + data["search"][0]["id"]
    except Exception:
        pass
    return None

def link_entities_to_wikidata(triples):
    entity_uris = {}

    # Extrair todas as entidades únicas (subject e object)
    entities = set()
    for subj, _, obj in triples:
        entities.add(subj)
        if isinstance(obj, str):  # evitar booleanos/literals
            entities.add(obj)

    for entity in sorted(entities):
        uri = search_wikidata_entity(entity)
        if uri is None:
            uri = LOCAL_PREFIX + quote(entity.replace(" ", "_"))
        entity_uris[entity] = uri

    return entity_uris
