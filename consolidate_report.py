
import json
from pathlib import Path
from datetime import datetime


# -----------------------------------
# PROJECT CONFIGURATION
# -----------------------------------

BASE_DIR = Path(__file__).resolve().parent

SENTIMENT_FILE = BASE_DIR / "sentiment_analysis.json"

EVIDENCE_FILE = BASE_DIR / "evaluated_evidence.json"

OUTPUT_FILE = BASE_DIR / "regional_intelligence.json"


# -----------------------------------
# LOAD JSON FILES
# -----------------------------------

def load_json(file_path):

    with open(file_path, "r", encoding="utf-8") as file:

        return json.load(file)


# -----------------------------------
# EXTRACT REGIONAL EVIDENCE
# -----------------------------------

def extract_regional_evidence(data):

    regional_data = {}

    for article in data["evidence"]:

        if article["relevance_status"] != "relevant":
            continue

        region = article["region"]

        if region not in regional_data:
            regional_data[region] = {
                "state": article["state"],
                "article_count": 0,
                "evidence_urls": []
            }

        regional_data[region]["article_count"] += 1

        url = article.get("article_url")

        if url and url not in regional_data[region]["evidence_urls"]:
            regional_data[region]["evidence_urls"].append(url)

    return regional_data


# -----------------------------------
# CONSOLIDATE REGIONAL REPORT
# -----------------------------------

def consolidate_report(sentiment, regional_evidence):

    regional_insights = sentiment.get("regional_insights", [])

    report = {

        "project": "Sankranthi Regional Intelligence",

        "festival": sentiment.get(
            "festival",
            "Sankranthi and Pongal 2027"
        ),

        "generated_at": datetime.now().isoformat(),

        "overall_summary": sentiment.get(
            "overall_summary", ""
        ),

        "regional_evidence": regional_evidence,

        "regional_insights": regional_insights,

        "cultural_analysis": sentiment.get(
            "cultural_analysis", {}
        ),

        "business_analysis": sentiment.get(
            "business_analysis", {}
        ),

        "agricultural_analysis": sentiment.get(
            "agricultural_analysis", {}
        ),

        "business_recommendations": sentiment.get(
            "business_recommendations", []
        ),

        "evidence_limitations": sentiment.get(
            "evidence_limitations", []
        )

    }

    return report


# -----------------------------------
# VALIDATE REPORT
# -----------------------------------

def validate_report(report):

    required_fields = [
        "project",
        "festival",
        "overall_summary",
        "regional_evidence",
        "regional_insights",
        "cultural_analysis",
        "business_analysis",
        "agricultural_analysis",
        "business_recommendations",
        "evidence_limitations"
    ]

    for field in required_fields:

        if field not in report:
            raise ValueError(
                f"Missing report field: {field}"
            )

    if not isinstance(report["regional_evidence"], dict):
        raise ValueError("Regional evidence must be an object")

    if not isinstance(report["regional_insights"], list):
        raise ValueError("Regional insights must be a list")

    return True


# -----------------------------------
# SAVE FINAL REPORT
# -----------------------------------

def save_report(report):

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


# -----------------------------------
# MAIN PROGRAM
# -----------------------------------

def main():

    print("\n" + "=" * 55)

    print("     REGIONAL INTELLIGENCE CONSOLIDATION")

    print("=" * 55)

    try:

        sentiment = load_json(SENTIMENT_FILE)

        evidence = load_json(EVIDENCE_FILE)

        print("\nSentiment analysis loaded successfully.")

        regional_evidence = extract_regional_evidence(
            evidence
        )

        print(
            "Regions identified:",
            len(regional_evidence)
        )

        report = consolidate_report(
            sentiment,
            regional_evidence
        )

        validate_report(report)

        save_report(report)

        print("\nReport validation successful.")

        print(
            "Regional insights:",
            len(report["regional_insights"])
        )

        print(
            "Business recommendations:",
            len(report["business_recommendations"])
        )

        print(
            "\nOutput saved to:",
            OUTPUT_FILE.name
        )

        print("\nRegional consolidation completed!")

    except FileNotFoundError as error:

        print("Required file not found:", error)

    except json.JSONDecodeError as error:

        print("Invalid JSON:", error)

    except ValueError as error:

        print("Validation error:", error)

    except Exception as error:

        print("Consolidation failed:", error)


if __name__ == "__main__":

    main()
