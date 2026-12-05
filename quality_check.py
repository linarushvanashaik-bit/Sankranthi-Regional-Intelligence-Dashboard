
import json
from pathlib import Path


# -----------------------------------
# PROJECT CONFIGURATION
# -----------------------------------

BASE_DIR = Path(__file__).resolve().parent

REQUIRED_FILES = {
    "Evidence": "evaluated_evidence.json",
    "Sentiment": "sentiment_analysis.json",
    "Regional": "regional_intelligence.json",
    "Business": "business_intelligence.json",
    "Final Report": "sankranthi_final_report.json",
    "Source Coverage": "source_coverage.json"
}

TARGET_STATES = [
    "Andhra Pradesh",
    "Telangana",
    "Tamil Nadu",
    "Kerala",
    "Karnataka"
]


# -----------------------------------
# TEST RESULTS
# -----------------------------------

results = []


def record_test(name, passed, message):

    results.append({
        "test": name,
        "status": "PASS" if passed else "FAIL",
        "message": message
    })

    symbol = "PASS" if passed else "FAIL"

    print(f"[{symbol}] {name}: {message}")


# -----------------------------------
# CHECK FILE EXISTENCE
# -----------------------------------

def check_files():

    print("\n1. CHECKING PROJECT FILES")

    loaded_files = {}

    for name, filename in REQUIRED_FILES.items():

        file_path = BASE_DIR / filename

        if not file_path.exists():

            record_test(
                f"{name} file",
                False,
                f"{filename} not found"
            )

            continue

        try:

            with open(
                file_path,
                "r",
                encoding="utf-8"
            ) as file:

                loaded_files[name] = json.load(file)

            record_test(
                f"{name} file",
                True,
                f"{filename} exists and contains valid JSON"
            )

        except json.JSONDecodeError as error:

            record_test(
                f"{name} JSON",
                False,
                str(error)
            )

        except OSError as error:

            record_test(
                f"{name} file",
                False,
                str(error)
            )

    return loaded_files


# -----------------------------------
# CHECK EVIDENCE
# -----------------------------------

def check_evidence(data):

    print("\n2. CHECKING EVIDENCE")

    evidence_data = data.get("Evidence")

    if evidence_data is None:
        return

    articles = evidence_data.get("evidence")

    if not isinstance(articles, list):

        record_test(
            "Evidence structure",
            False,
            "Evidence must be a list"
        )

        return

    record_test(
        "Evidence structure",
        True,
        f"{len(articles)} articles loaded"
    )

    relevant = [
        article for article in articles
        if isinstance(article, dict)
        and article.get("relevance_status") == "relevant"
    ]

    record_test(
        "Relevant evidence",
        len(relevant) > 0,
        f"{len(relevant)} relevant articles found"
    )

    valid_urls = [
        article for article in relevant
        if isinstance(article.get("article_url"), str)
        and article["article_url"].startswith(("http://", "https://"))
    ]

    record_test(
        "Evidence URLs",
        len(valid_urls) > 0,
        f"{len(valid_urls)} relevant articles have HTTP(S) URLs"
    )


# -----------------------------------
# CHECK SENTIMENT REPORT
# -----------------------------------

def check_sentiment(data):

    print("\n3. CHECKING SENTIMENT REPORT")

    report = data.get("Sentiment")

    if report is None:
        return

    required = [
        "festival",
        "overall_summary",
        "regional_insights",
        "cultural_analysis",
        "business_analysis",
        "agricultural_analysis",
        "business_recommendations",
        "evidence_limitations"
    ]

    missing = [
        field for field in required
        if field not in report
    ]

    record_test(
        "Sentiment sections",
        len(missing) == 0,
        "All required sections exist"
        if not missing
        else f"Missing: {missing}"
    )

    for section in [
        "regional_insights",
        "business_recommendations",
        "evidence_limitations"
    ]:

        record_test(
            f"Sentiment {section}",
            isinstance(report.get(section), list),
            f"{section} must be a list"
        )


# -----------------------------------
# CHECK BUSINESS REPORT
# -----------------------------------

def check_business(data):

    print("\n4. CHECKING BUSINESS REPORT")

    report = data.get("Business")

    if report is None:
        return

    for field in [
        "business_outlook",
        "opportunities",
        "business_risks",
        "sector_insights",
        "regional_recommendations",
        "evidence_limitations"
    ]:

        record_test(
            f"Business {field}",
            field in report,
            f"{field} exists"
            if field in report
            else f"{field} is missing"
        )

    for field in [
        "opportunities",
        "business_risks",
        "sector_insights",
        "regional_recommendations",
        "evidence_limitations"
    ]:

        record_test(
            f"Business {field} type",
            isinstance(report.get(field), list),
            "Valid list"
            if isinstance(report.get(field), list)
            else "Expected a list"
        )


# -----------------------------------
# CHECK REGIONAL COVERAGE
# -----------------------------------

def check_coverage(data):

    print("\n5. CHECKING REGIONAL COVERAGE")

    report = data.get("Source Coverage")

    if report is None:
        return

    coverage = report.get("regional_sources", {})

    covered = set(
        report.get("source_coverage", {}).get(
            "states_covered", []
        )
    )

    missing = set(
        report.get("source_coverage", {}).get(
            "states_without_evidence", []
        )
    )

    record_test(
        "Five-state coverage structure",
        all(state in coverage for state in TARGET_STATES),
        "All five states have coverage entries"
    )

    record_test(
        "Coverage classification",
        covered.isdisjoint(missing)
        and covered.union(missing) == set(TARGET_STATES),
        "States are classified as covered or without evidence"
    )

    for state in TARGET_STATES:

        details = coverage.get(state)

        if not isinstance(details, dict):
            continue

        record_test(
            f"{state} article count",
            isinstance(details.get("article_count"), int)
            and details["article_count"] >= 0,
            f"Article count: {details.get('article_count')}"
        )


# -----------------------------------
# CHECK FINAL REPORT
# -----------------------------------

def check_final_report(data):

    print("\n6. CHECKING FINAL REPORT")

    report = data.get("Final Report")

    if report is None:
        return

    required = [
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

    missing = [
        field for field in required
        if field not in report
    ]

    record_test(
        "Final report structure",
        len(missing) == 0,
        "All master report sections exist"
        if not missing
        else f"Missing sections: {missing}"
    )

    record_test(
        "Festival identification",
        report.get("festival") == "Sankranthi and Pongal 2027",
        str(report.get("festival"))
    )

    record_test(
        "Final sentiment structure",
        isinstance(report.get("sentiment_analysis"), dict)
        and all(
            section in report["sentiment_analysis"]
            for section in ["cultural", "business", "agricultural"]
        ),
        "Cultural, business and agricultural sections checked"
    )


# -----------------------------------
# PRINT FINAL RESULTS
# -----------------------------------

def print_summary():

    print("\n" + "=" * 55)

    print("          PROJECT QUALITY REPORT")

    print("=" * 55)

    passed = sum(
        result["status"] == "PASS"
        for result in results
    )

    failed = sum(
        result["status"] == "FAIL"
        for result in results
    )

    print("\nTotal tests:", len(results))
    print("Passed:", passed)
    print("Failed:", failed)

    if failed == 0:

        print("\nALL QUALITY CHECKS PASSED!")

    else:

        print("\nSOME TESTS NEED ATTENTION.")

    print("=" * 55)


# -----------------------------------
# MAIN PROGRAM
# -----------------------------------

def main():

    print("\n" + "=" * 55)

    print("     SANKRANTHI PROJECT QUALITY TESTING")

    print("=" * 55)

    data = check_files()

    check_evidence(data)

    check_sentiment(data)

    check_business(data)

    check_coverage(data)

    check_final_report(data)

    print_summary()


if __name__ == "__main__":

    main()
