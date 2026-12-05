
import json
import re

from pathlib import Path
from datetime import datetime, timezone


# -----------------------------------
# PROJECT FILES
# -----------------------------------

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "evidence.json"
OUTPUT_FILE = BASE_DIR / "evaluated_evidence.json"


# -----------------------------------
# RELEVANCE KEYWORDS
# -----------------------------------

KEYWORDS = {
    "cultural": [
        "sankranthi", "sankranti", "pongal",
        "harvest festival", "celebration",
        "tradition", "kolam", "rangoli",
        "temple", "festival", "kite"
    ],

    "business": [
        "market", "retail", "sales",
        "shopping", "demand", "business",
        "textile", "gold", "jewellery",
        "jewelry", "tourism", "hospitality",
        "transport", "price", "trade",
        "consumer"
    ],

    "agricultural": [
        "agriculture", "farmer", "harvest",
        "paddy", "rice", "sugarcane",
        "crop", "procurement", "mandi",
        "yield", "cultivation", "farming"
    ]
}


# -----------------------------------
# LOAD EVIDENCE
# -----------------------------------

def load_evidence():

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data


# -----------------------------------
# TEXT CLEANING
# -----------------------------------

def prepare_text(article):

    title = article.get("title", "")
    description = article.get("description", "")

    combined = f"{title} {description}".lower()

    combined = re.sub(r"\s+", " ", combined)

    return combined


# -----------------------------------
# KEYWORD ANALYSIS
# -----------------------------------

def find_matching_dimensions(text):

    matched_dimensions = []
    matched_keywords = {}

    for dimension, keywords in KEYWORDS.items():

        matches = [
            keyword
            for keyword in keywords
            if keyword in text
        ]

        if matches:
            matched_dimensions.append(dimension)
            matched_keywords[dimension] = matches

    return matched_dimensions, matched_keywords


# -----------------------------------
# ARTICLE QUALITY CHECKS
# -----------------------------------

def quality_checks(article):

    checks = {
        "title_available": bool(article.get("title")),
        "publisher_available": (
            article.get("publisher", "").lower() != "unknown"
            and bool(article.get("publisher"))
        ),
        "publication_date_available": bool(
            article.get("published_at")
        ),
        "https_url_available": (
            article.get("article_url", "").startswith("https://")
        )
    }

    return checks


# -----------------------------------
# RELEVANCE SCORING
# -----------------------------------

def calculate_score(article, matched_dimensions):

    score = 0

    text = prepare_text(article)

    # Festival-related evidence
    festival_words = [
        "sankranthi", "sankranti", "pongal"
    ]

    if any(word in text for word in festival_words):
        score += 40

    # Regional name mentioned in article
    region = article.get("region", "").lower()

    if region and region in text:
        score += 20

    # Relevant analysis dimensions
    score += min(len(matched_dimensions) * 10, 30)

    # Basic metadata completeness
    checks = quality_checks(article)

    if checks["publisher_available"]:
        score += 5

    if checks["publication_date_available"]:
        score += 5

    return min(score, 100)


# -----------------------------------
# CLASSIFY EVIDENCE
# -----------------------------------

def classify_evidence(score):

    if score >= 60:
        return "relevant"

    elif score >= 35:
        return "needs_review"

    else:
        return "low_relevance"


# -----------------------------------
# EVALUATE ALL ARTICLES
# -----------------------------------

def evaluate_articles(articles):

    evaluated = []

    for article in articles:

        text = prepare_text(article)

        dimensions, keywords = find_matching_dimensions(text)

        score = calculate_score(
            article,
            dimensions
        )

        result = article.copy()

        result["matched_dimensions"] = dimensions

        result["matched_keywords"] = keywords

        result["relevance_score"] = score

        result["relevance_status"] = classify_evidence(score)

        result["quality_checks"] = quality_checks(article)

        evaluated.append(result)

    return evaluated


# -----------------------------------
# SAVE EVALUATED EVIDENCE
# -----------------------------------

def save_results(original_data, evaluated):

    summary = {
        "total_articles": len(evaluated),

        "relevant_articles": sum(
            item["relevance_status"] == "relevant"
            for item in evaluated
        ),

        "articles_needing_review": sum(
            item["relevance_status"] == "needs_review"
            for item in evaluated
        ),

        "low_relevance_articles": sum(
            item["relevance_status"] == "low_relevance"
            for item in evaluated
        )
    }

    report = {
        "project": "Sankranthi Regional Intelligence",

        "evaluation_date": datetime.now(
            timezone.utc
        ).isoformat(),

        "summary": summary,

        "evidence": evaluated,

        "evaluation_method": (
            "Rule-based keyword relevance and metadata checks"
        )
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

    return summary


# -----------------------------------
# MAIN PROGRAM
# -----------------------------------

def main():

    print("\n" + "=" * 55)
    print("       EVIDENCE QUALITY ENGINE")
    print("=" * 55)

    try:

        data = load_evidence()

        articles = data["evidence"]

        evaluated = evaluate_articles(articles)

        summary = save_results(
            data,
            evaluated
        )

        print("\nEVALUATION SUMMARY")
        print("=" * 55)

        print("Total articles:", summary["total_articles"])

        print(
            "Relevant articles:",
            summary["relevant_articles"]
        )

        print(
            "Needs review:",
            summary["articles_needing_review"]
        )

        print(
            "Low relevance:",
            summary["low_relevance_articles"]
        )

        print("\nOutput saved to:", OUTPUT_FILE.name)

        print("\nEvidence evaluation completed successfully!")

    except FileNotFoundError:
        print("Error: evidence.json was not found.")

    except json.JSONDecodeError:
        print("Error: evidence.json contains invalid JSON.")

    except KeyError as error:
        print("Missing required field:", error)


if __name__ == "__main__":
    main()
