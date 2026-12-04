
from datetime import datetime, timezone, timedelta
from uuid import uuid4
from pathlib import Path

from qdrant_client import QdrantClient, models
from sklearn.feature_extraction.text import HashingVectorizer


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "qdrant_data"

COLLECTION = "agent_facts"
VECTOR_SIZE = 384

vectorizer = HashingVectorizer(
    n_features=VECTOR_SIZE,
    alternate_sign=False,
    norm="l2",
    stop_words="english"
)

client = QdrantClient(path=str(DB_PATH))


def initialize():
    if not client.collection_exists(COLLECTION):
        client.create_collection(
            collection_name=COLLECTION,
            vectors_config=models.VectorParams(
                size=VECTOR_SIZE,
                distance=models.Distance.COSINE
            )
        )


def embed(text):
    vector = vectorizer.transform([text]).toarray()[0]
    return vector.tolist()



def store_fact(fact, expiry_days=90):
    initialize()

    fact = fact.strip()

    if not fact:
        return

    # Check whether the fact already exists
    records, _ = client.scroll(
        collection_name=COLLECTION,
        limit=1000,
        with_payload=True,
        with_vectors=False
    )

    for record in records:
        payload = record.payload or {}

        if payload.get("fact", "").strip().lower() == fact.lower():
            print("Duplicate fact skipped:", fact)
            return

    now = datetime.now(timezone.utc)
    expires = now + timedelta(days=expiry_days)

    client.upsert(
        collection_name=COLLECTION,
        points=[
            models.PointStruct(
                id=str(uuid4()),
                vector=embed(fact),
                payload={
                    "fact": fact,
                    "created_at": now.isoformat(),
                    "expires_at": expires.isoformat()
                }
            )
        ]
    )

    print("Stored fact:", fact)



def retrieve_facts(query, limit=3):
    initialize()

    results = client.query_points(
        collection_name=COLLECTION,
        query=embed(query),
        limit=limit,
        with_payload=True
    )

    now = datetime.now(timezone.utc)
    facts = []

    for point in results.points:
        payload = point.payload or {}

        expiry = datetime.fromisoformat(
            payload["expires_at"]
        )

        if expiry > now:
            facts.append(payload["fact"])

    return facts


def list_facts():
    initialize()

    records, _ = client.scroll(
        collection_name=COLLECTION,
        limit=1000,
        with_payload=True,
        with_vectors=False
    )

    now = datetime.now(timezone.utc)

    valid = []

    for record in records:
        payload = record.payload or {}
        expiry = datetime.fromisoformat(
            payload["expires_at"]
        )

        if expiry > now:
            valid.append(record)

    return valid


def delete_fact(fact_id):
    initialize()

    client.delete(
        collection_name=COLLECTION,
        points_selector=models.PointIdsList(
            points=[fact_id]
        )
    )

    print("Deleted fact:", fact_id)


def delete_all_facts():
    initialize()

    client.delete(
        collection_name=COLLECTION,
        points_selector=models.FilterSelector(
            filter=models.Filter(must=[])
        )
    )

    print("All stored facts deleted.")

def close_memory():
    client.close()

def remove_duplicate_facts():

    initialize()

    records, _ = client.scroll(
        collection_name=COLLECTION,
        limit=1000,
        with_payload=True,
        with_vectors=False
    )

    seen = set()
    duplicates = []

    for record in records:
        fact = (record.payload or {}).get("fact", "").strip().lower()

        if fact in seen:
            duplicates.append(record.id)
        else:
            seen.add(fact)

    if duplicates:
        client.delete(
            collection_name=COLLECTION,
            points_selector=models.PointIdsList(
                points=duplicates
            )
        )

    print("Duplicate records removed:", len(duplicates))