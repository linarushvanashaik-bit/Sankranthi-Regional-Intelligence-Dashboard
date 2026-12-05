
import json
import re
import time
import requests

from pathlib import Path
from datetime import datetime, timezone
from urllib.parse import quote_plus
from email.utils import parsedate_to_datetime


# Project paths
BASE_DIR = Path(__file__).resolve().parent

REGIONS_FILE = BASE_DIR / "regions.json"
OUTPUT_FILE = BASE_DIR / "evidence.json"

# Google News RSS endpoint
RSS_URL = "https://news.google.com/rss/search"

MAX_ARTICLES_PER_REGION = 5


def load_regions():
    """Load candidate regions from JSON."""

    with open(REGIONS_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data["regions"]


def clean_text(text):
    """Remove HTML tags and unnecessary whitespace."""

    if not text:
        return ""

    text = re.sub(r"<[^>]+>", " ", text)

    return " ".join(text.split())


def format_date(date_text):
    """Convert publication date into ISO format."""

    if not date_text:
        return None

    try:
        date_value = parsedate_to_datetime(date_text)
        return date_value.isoformat()

    except (ValueError, TypeError, OverflowError):
        return None


def create_search_query(region_name):
    """Create a regional festival research query."""

    return (
        f'"{region_name}" '
        '(Sankranthi OR Sankranti OR Pongal) '
        '(business OR market OR agriculture OR harvest '
        'OR retail OR festival) when:30d'
    )


def fetch_articles(region_name, state_name):
    """Retrieve regional news articles through RSS."""

    query = create_search_query(region_name)

    params = {
        "q": query,
        "hl": "en-IN",
        "gl": "IN",
        "ceid": "IN:en"
    }

    headers = {
        "User-Agent": "SankranthiRegionalIntelligence/1.0"
    }

    print(f"\nSearching: {region_name}, {state_name}")

    try:
        response = requests.get(
            RSS_URL,
            params=params,
            headers=headers,
            timeout=20
        )

        response.raise_for_status()

        import xml.etree.ElementTree as ET

        root = ET.fromstring(response.content)

        articles = []

        for item in root.findall(".//item"):

            title = item.findtext("title", default="").strip()

            link = item.findtext("link", default="").strip()

            description = clean_text(
                item.findtext("description", default="")
            )

            published = item.findtext("pubDate", default="")

            source_element = item.find("source")

            publisher = (
                source_element.text.strip()
                if source_element is not None
                and source_element.text
                else "Unknown"
            )

            if not title or not link:
                continue

            if not link.startswith("https://"):
                continue

            article = {
                "state": state_name,
                "region": region_name,
                "title": title,
                "description": description,
                "publisher": publisher,
                "article_url": link,
                "published_at": format_date(published),
                "search_query": query,
                "discovery_source": "Google News RSS",
                "retrieved_at": datetime.now(
                    timezone.utc
                ).isoformat()
            }

            articles.append(article)

            if len(articles) >= MAX_ARTICLES_PER_REGION:
                break

        print(f"Articles collected: {len(articles)}")

        return articles, None

    except requests.RequestException as error:

        message = f"Network error: {error}"

        print(message)

        return [], message

    except Exception as error:

        message = f"Collection error: {error}"

        print(message)

        return [], message


def remove_duplicates(articles):
    """Remove duplicate article URLs."""

    unique_articles = []
    seen_urls = set()

    for article in articles:

        url = article["article_url"].split("?")[0].rstrip("/")

        if url not in seen_urls:

            seen_urls.add(url)
            unique_articles.append(article)

    return unique_articles


def save_evidence(evidence, errors):
    """Save collected research into JSON."""

    report = {
        "project": "Sankranthi Regional Intelligence",
        "collection_date": datetime.now(
            timezone.utc
        ).isoformat(),
        "total_articles": len(evidence),
        "total_collection_errors": len(errors),
        "evidence": evidence,
        "collection_errors": errors
    }

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"\nEvidence saved to: {OUTPUT_FILE.name}")


def main():

    print("\n" + "=" * 55)
    print("       EVIDENCE COLLECTION ENGINE")
    print("=" * 55)

    try:

        regions = load_regions()

        all_articles = []
        errors = []

        for state_data in regions:

            state_name = state_data["state"]

            for region in state_data["candidates"]:

                region_name = region["name"]

                articles, error = fetch_articles(
                    region_name,
                    state_name
                )

                all_articles.extend(articles)

                if error:
                    errors.append({
                        "state": state_name,
                        "region": region_name,
                        "error": error
                    })

                time.sleep(0.5)

        unique_articles = remove_duplicates(
            all_articles
        )

        save_evidence(unique_articles, errors)

        print("\n" + "=" * 55)
        print("COLLECTION SUMMARY")
        print("=" * 55)

        print("Regions searched:", sum(
            len(state["candidates"])
            for state in regions
        ))

        print("Articles retrieved:", len(all_articles))

        print("Unique articles:", len(unique_articles))

        print("Collection errors:", len(errors))

        print("\nEvidence collection completed.")

    except FileNotFoundError as error:
        print(f"Required file missing: {error}")

    except (KeyError, json.JSONDecodeError) as error:
        print(f"Configuration problem: {error}")


if __name__ == "__main__":
    main()
