
import json
from pathlib import Path
from datetime import datetime


# -----------------------------------
# PROJECT CONFIGURATION
# -----------------------------------

BASE_DIR = Path(__file__).resolve().parent

FILES = {
    "evidence": BASE_DIR / "evaluated_evidence.json",
    "sentiment": BASE_DIR / "sentiment_analysis.json",
    "regional": BASE_DIR / "regional_intelligence.json",
    "business": BASE_DIR / "business_intelligence.json"
}

OUTPUT_FILE = BASE_DIR / "sankranthi_final_report.json"


# -----------------------------------
# LOAD JSON FILE
# -----------------------------------

def load_json(file_path):

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# -----------------------------------
# BUILD MASTER REPORT
# -----------------------------------

def build_final_report(data):

    evidence = data["evidence"]
    sentiment = data["sentiment"]
    regional = data["regional"]
    business = data["business"]

    relevant_articles = [
        article for article in evidence.get("evidence", [])
        if article.get("relevance_status") == "relevant"
    ]

    report = {

        "project": "Sankranthi Regional Intelligence",

        "festival": "Sankranthi and Pongal 2027",

        "report_generated_at": datetime.now().isoformat(),

        "project_overview": {
            "objective": (
                "Analyze cultural, business and agricultural "
                "sentiment for the 2027 Sankranthi and Pongal season."
            ),
            "states_covered": [
                "Andhra Pradesh",
                "Telangana",
                "Tamil Nadu",
                "Kerala",
                "Karnataka"
            ]
        },

        "evidence_summary": {
            "total_articles": len(evidence.get("evidence", [])),
            "relevant_articles": len(relevant_articles),
            "regions_identified": len(
                regional.get("regional_evidence", {})
            )
        },

        "overall_summary": sentiment.get(
            "overall_summary", ""
        ),

        "sentiment_analysis": {
            "cultural": sentiment.get(
                "cultural_analysis", {}
            ),
            "business": sentiment.get(
                "business_analysis", {}
            ),
            "agricultural": sentiment.get(
                "agricultural_analysis", {}
            )
        },

        "regional_intelligence": {
            "regional_evidence": regional.get(
                "regional_evidence", {}
            ),
            "regional_insights": regional.get(
                "regional_insights", []
            )
        },

        "business_intelligence": {
            "business_outlook": business.get(
                "business_outlook", ""
            ),
            "opportunities": business.get(
                "opportunities", []
            ),
            "risks": business.get(
                "business_risks", []
            ),
            "sector_insights": business.get(
                "sector_insights", []
            ),
            "recommendations": business.get(
                "regional_recommendations", []
            )
        },

        "general_recommendations": sentiment.get(
            "business_recommendations", []
        ),

        "evidence_limitations": {
            "sentiment": sentiment.get(
                "evidence_limitations", []
            ),
            "business": business.get(
                "evidence_limitations", []
            )
        }

    }

    return report


# -----------------------------------
# VALIDATE MASTER REPORT
# -----------------------------------

def validate_report(report):

    required_sections = [
        "project",
        "festival",
        "project_overview",
        "evidence_summary",
        "overall_summary",
        "sentiment_analysis",
        "regional_intelligence",
        "business_intelligence",
        "general_recommendations",
        "evidence_limitations"
    ]

    for section in required_sections:

        if section not in report:

            raise ValueError(
                f"Missing section: {section}"
            )

    if not isinstance(
        report["sentiment_analysis"], dict
    ):
        raise ValueError("Invalid sentiment analysis")

    if not isinstance(
        report["business_intelligence"], dict
    ):
        raise ValueError("Invalid business intelligence")

    if not isinstance(
        report["regional_intelligence"], dict
    ):
        raise ValueError("Invalid regional intelligence")

    if not isinstance(
        report["evidence_summary"]["total_articles"], int
    ):
        raise ValueError("Invalid article count")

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

    print("\n" + "=" * 60)

    print("       SANKRANTHI FINAL REPORT GENERATOR")

    print("=" * 60)

    try:

        data = {}

        for name, file_path in FILES.items():

            data[name] = load_json(file_path)

            print(f"{name.title()} data loaded successfully.")

        print("\nCombining all intelligence reports...")

        final_report = build_final_report(data)

        print("Validating master report...")

        validate_report(final_report)

        save_report(final_report)

        print("\n" + "=" * 60)

        print("FINAL PROJECT SUMMARY")

        print("=" * 60)

        print(
            "Total articles:",
            final_report["evidence_summary"]["total_articles"]
        )

        print(
            "Relevant articles:",
            final_report["evidence_summary"]["relevant_articles"]
        )

        print(
            "Regions identified:",
            final_report["evidence_summary"]["regions_identified"]
        )

        print(
            "Business opportunities:",
            len(
                final_report["business_intelligence"]["opportunities"]
            )
        )

        print(
            "Business risks:",
            len(
                final_report["business_intelligence"]["risks"]
            )
        )

        print("\nMaster report saved:", OUTPUT_FILE.name)

        print("\nFINAL REPORT GENERATED SUCCESSFULLY!")

    except FileNotFoundError as error:

        print("Missing input file:", error)

    except json.JSONDecodeError as error:

        print("Invalid JSON:", error)

    except ValueError as error:

        print("Report validation failed:", error)

    except Exception as error:

        print("Report generation failed:", error)


if __name__ == "__main__":

    main()
