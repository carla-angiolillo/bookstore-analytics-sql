import os
import time
import json
import requests

OPENLIBRARY_SEARCH_URL = "https://openlibrary.org/search.json"
HEADERS= {
    "User-Agent" : "BookstoreAnalyticsPortfolio/1.0 (https://github.com/carla-angiolillo/bookstore-analytics-sql)"
}

SUBJECTS = ["literary fiction", "history", "philosophy", "sociology", "poetry"]

os.makedirs("data", exist_ok=True)
raw_batches= []

for subject in SUBJECTS:
    params = {
        "subject": subject,
        "language": "eng",
        "limit": 40,
        "fields": "key,title,author_name,author_key,first_publish_year,publisher,isbn,number_of_pages_median,language,subject",
    }

    docs = []
    for attempt in range(1, 4):
        response = requests.get(
            OPENLIBRARY_SEARCH_URL,
            params=params,
            headers=HEADERS,
            timeout=20,
        )

        if response.status_code == 200:
            docs = response.json().get("docs", [])
            if len(docs) > 0:
                break
            print(f"RETRY {attempt}/3 | {subject}: returned 0 books")
        else:
            print(f"RETRY {attempt}/3 | {subject}: status code {response.status_code}")

        time.sleep(2)

    if docs:
        raw_batches.append({
            "subject": subject,
            "docs": docs,
        })
        print(f"OK | {subject}: {len(docs)} books")
    else:
        print(f"EMPTY | {subject}: 0 books after 3 attempts")

    time.sleep(1)

with open("data/raw_openlibrary.json","w", encoding="utf-8") as file:
    json.dump(raw_batches, file, ensure_ascii=False, indent=2)

total_books = sum(len(batch["docs"]) for batch in raw_batches)
print(f"\nSaved {len(raw_batches)} batches to data/raw_openlibrary.json")

