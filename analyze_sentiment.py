import json
import os

from pathlib import Path
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate


# -----------------------------------
# PROJECT CONFIGURATION
# -----------------------------------

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "evaluated_evidence.json"

OUTPUT_FILE = BASE_DIR / "sentiment_analysis.json"

# Load environment variables from .env
load_dotenv(BASE_DIR / ".env")


# -----------------------------------
# API KEY CONFIGURATION
# -----------------------------------

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    raise ValueError(
        "Gemini API key not found. Check your .env file."
    )

print("Gemini API key loaded successfully!")


# -----------------------------------
# GEMINI MODEL
# -----------------------------------

def create_model():

    return ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=GOOGLE_API_KEY
    )


# -----------------------------------
# LOAD RELEVANT EVIDENCE
# -----------------------------------

def load_relevant_evidence():

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    relevant_articles = [
        article
        for article in data["evidence"]
        if article["relevance_status"] == "relevant"
    ]

    return relevant_articles


# -----------------------------------
# PREPARE EVIDENCE
# -----------------------------------

def prepare_evidence(articles):

    prepared = []

    for article in articles:

        prepared.append({

            "region": article["region"],
            "state": article["state"],
            "title": article["title"],
            "description": article["description"],
            "publisher": article["publisher"],
            "article_url": article["article_url"],
            "published_at": article["published_at"],
            "matched_dimensions": article["matched_dimensions"],
            "relevance_score": article["relevance_score"]

        })

    return prepared


# -----------------------------------
# AI ANALYSIS PROMPT
# -----------------------------------

def create_analysis_prompt():

    return ChatPromptTemplate.from_messages([

        (
            "system",
            """
            You are a regional business intelligence analyst.

            Analyse the supplied news evidence for the
            upcoming 2027 Sankranthi and Pongal season.

            Your analysis must cover:

            1. Cultural sentiment
            2. Business sentiment
            3. Agricultural sentiment
            4. Business opportunities
            5. Business risks
            6. Regional insights
            7. Practical recommendations

            IMPORTANT RULES:

            - Use only the supplied evidence.
            - Never invent statistics or market figures.
            - Do not assume missing information is positive.
            - Clearly identify insufficient evidence.
            - Distinguish reported facts from interpretations.
            - Do not claim that an article proves a trend.
            - Mention the region connected to each insight.
            - If evidence is contradictory, explain the difference.

            Return valid JSON only.

            Use this structure:

            {{
                "festival": "Sankranthi and Pongal 2027",
                "overall_summary": "...",
                "regional_insights": [],
                "cultural_analysis": {{
                    "sentiment": "positive/negative/neutral/mixed/insufficient_evidence",
                    "key_observations": [],
                    "evidence_urls": []
                }},
                "business_analysis": {{
                    "sentiment": "positive/negative/neutral/mixed/insufficient_evidence",
                    "key_observations": [],
                    "opportunities": [],
                    "risks": [],
                    "evidence_urls": []
                }},
                "agricultural_analysis": {{
                    "sentiment": "positive/negative/neutral/mixed/insufficient_evidence",
                    "key_observations": [],
                    "opportunities": [],
                    "risks": [],
                    "evidence_urls": []
                }},
                "business_recommendations": [],
                "evidence_limitations": []
            }}
            """
        ),

        (
            "human",
            """
            Analyse the following regional evidence:

            {evidence}

            Return the requested JSON report.
            """
        )

    ])


# -----------------------------------
# RUN AI ANALYSIS
# -----------------------------------

def run_analysis(model, evidence):

    prompt = create_analysis_prompt()

    chain = prompt | model

    response = chain.invoke({

        "evidence": json.dumps(
            evidence,
            ensure_ascii=False,
            indent=2
        )

    })

    content = response.content

    if isinstance(content, str):
        return content

    if isinstance(content, list):

        text_parts = []

        for block in content:

            if isinstance(block, str):
                text_parts.append(block)

            elif isinstance(block, dict):

                block_text = block.get("text")

                if isinstance(block_text, str):
                    text_parts.append(block_text)

        if text_parts:
            return "\n".join(text_parts)

    raise ValueError(
        "Gemini did not return a readable text response."
    )


# -----------------------------------
# VALIDATE AI JSON
# -----------------------------------

def validate_response(response_text):

    cleaned = response_text.strip()

    if cleaned.startswith("```"):

        cleaned = cleaned.replace("```json", "", 1)

        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]

    report = json.loads(cleaned.strip())

    required_sections = [
        "festival",
        "overall_summary",
        "regional_insights",
        "cultural_analysis",
        "business_analysis",
        "agricultural_analysis",
        "business_recommendations",
        "evidence_limitations"
    ]

    for section in required_sections:

        if section not in report:
            raise ValueError(
                f"Missing report section: {section}"
            )

    return report


# -----------------------------------
# SAVE REPORT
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
    print("     GEMINI REGIONAL INTELLIGENCE ENGINE")
    print("=" * 55)

    try:

        evidence = load_relevant_evidence()

        if not evidence:

            print("No relevant evidence available.")

            return

        print("\nRelevant articles loaded:", len(evidence))

        prepared_evidence = prepare_evidence(evidence)

        print("Connecting to Gemini through LangChain...")

        model = create_model()

        print("Running cultural, business and agricultural analysis...")

        response = run_analysis(
            model,
            prepared_evidence
        )

        report = validate_response(response)

        save_report(report)

        print("\n" + "=" * 55)
        print("AI ANALYSIS SUMMARY")
        print("=" * 55)

        print("Festival:", report["festival"])

        print(
            "Regional insights:",
            len(report["regional_insights"])
        )

        print(
            "Business recommendations:",
            len(report["business_recommendations"])
        )

        print("\nOutput saved to:", OUTPUT_FILE.name)

        print("\nGemini analysis completed successfully!")

    except FileNotFoundError as error:

        print("Required file not found:", error)

    except json.JSONDecodeError as error:

        print("Invalid JSON response:", error)

    except ValueError as error:

        print("Report validation failed:", error)

    except Exception as error:

        print("Analysis failed:", error)


if __name__ == "__main__":
    main()
