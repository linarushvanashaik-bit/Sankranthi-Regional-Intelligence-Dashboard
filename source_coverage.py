
import json
from pathlib import Path
from urllib.parse import urlparse


# -----------------------------------
# PROJECT CONFIGURATION
# -----------------------------------

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "evaluated_evidence.json"

OUTPUT_FILE = BASE_DIR / "source_coverage.json"

TARGET_STATES = [
    "Andhra Pradesh",
    "Telangana",
    "Tamil Nadu",
    "Kerala",
    "Karnataka"
]


# -----------------------------------
# LOAD EVIDENCE
# -----------------------------------

def load_evidence():

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data.get("evidence"), list):
        raise ValueError("Evidence must be a JSON list.")

    return data["evidence"]


# -----------------------------------
# EXTRACT WEBSITE DOMAIN
# -----------------------------------

def extract_domain(url):

    if not isinstance(url, str) or not url.strip():
        return None

    try:

        parsed = urlparse(url.strip())

        if parsed.scheme not in ("http", "https"):
            return None

        if not parsed.hostname:
            return None

        return parsed.hostname.lower().removeprefix("www.")

    except ValueError:

        return None


# -----------------------------------
# ANALYZE REGIONAL SOURCES
# -----------------------------------

def analyze_sources(articles):

    coverage = {}

    for state in TARGET_STATES:

        coverage[state] = {
            "article_count": 0,
            "regions": {},
            "websites": [],
            "sentiment_dimensions": []
        }

    for article in articles:

        if article.get("relevance_status") != "relevant":
            continue

        state = article.get("state")

        if state not in coverage:
            continue

        region = article.get("region") or "Unspecified"

        domain = extract_domain(
            article.get("article_url")
        )

        publisher = article.get("publisher")

        state_data = coverage[state]

        state_data["article_count"] += 1

        if region not in state_data["regions"]:
            state_data["regions"][region] = {
                "article_count": 0,
                "websites": []
            }

        region_data = state_data["regions"][region]

        region_data["article_count"] += 1

        if domain:

            if domain not in state_data["websites"]:
                state_data["websites"].append(domain)

            if domain not in region_data["websites"]:
                region_data["websites"].append(domain)

        elif publisher:

            # Retain publisher information when URL
            # does not provide a usable website domain.
            if publisher not in state_data["websites"]:
                state_data["websites"].append(publisher)

        dimensions = article.get("matched_dimensions", [])

        if isinstance(dimensions, list):

            for dimension in dimensions:

                if dimension not in state_data["sentiment_dimensions"]:
                    state_data["sentiment_dimensions"].append(
                        dimension
                    )

    return coverage


# -----------------------------------
# GENERATE COVERAGE SUMMARY
# -----------------------------------

def generate_summary(coverage):

    summary = {
        "states_covered": [],
        "states_without_evidence": [],
        "total_relevant_articles": 0
    }

    for state, details in coverage.items():

        summary["total_relevant_articles"] += details["article_count"]

        if details["article_count"] > 0:

            summary["states_covered"].append(state)

        else:

            summary["states_without_evidence"].append(state)

    return summary


# -----------------------------------
# SAVE REPORT
# -----------------------------------

def save_report(report):

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False
        )


# -----------------------------------
# MAIN PROGRAM
# -----------------------------------

def main():

    print("\n" + "=" * 55)

    print("     REGIONAL WEBSITE COVERAGE ANALYZER")

    print("=" * 55)

    try:

        articles = load_evidence()

        coverage = analyze_sources(articles)

        summary = generate_summary(coverage)

        report = {
            "project": "Sankranthi Business Sentiment Challenge",
            "source_coverage": summary,
            "regional_sources": coverage
        }

        save_report(report)

        print("\nREGIONAL SOURCE SUMMARY")

        for state, details in coverage.items():

            print("\nState:", state)

            print(
                "Relevant articles:",
                details["article_count"]
            )

            print(
                "Regions:",
                len(details["regions"])
            )

            print(
                "Websites:",
                len(details["websites"])
            )

            print(
                "Sentiment dimensions:",
                ", ".join(details["sentiment_dimensions"])
                or "Not available"
            )

        print("\nStates covered:", len(summary["states_covered"]))

        print(
            "States without evidence:",
            summary["states_without_evidence"]
        )

        print("\nOutput saved:", OUTPUT_FILE.name)

        print("\nSOURCE COVERAGE ANALYSIS COMPLETED!")

    except FileNotFoundError as error:

        print("Missing file:", error)

    except json.JSONDecodeError as error:

        print("Invalid JSON:", error)

    except ValueError as error:

        print("Validation error:", error)

    except Exception as error:

        print("Source analysis failed:", error)


if __name__ == "__main__":

    main()
