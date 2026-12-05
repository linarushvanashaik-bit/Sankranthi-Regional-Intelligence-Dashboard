
import json
from pathlib import Path
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate


# -----------------------------------
# PROJECT CONFIGURATION
# -----------------------------------

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "regional_intelligence.json"

OUTPUT_FILE = BASE_DIR / "business_intelligence.json"

load_dotenv(BASE_DIR / ".env")


# -----------------------------------
# GEMINI MODEL
# -----------------------------------

def create_model():

    return ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite"
    )


# -----------------------------------
# LOAD REGIONAL REPORT
# -----------------------------------

def load_report():

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# -----------------------------------
# BUSINESS INTELLIGENCE PROMPT
# -----------------------------------

def create_business_prompt():

    return ChatPromptTemplate.from_messages([

        (
            "system",
            """
            You are a professional regional business
            intelligence analyst.

            Analyze the supplied Sankranthi and Pongal
            2027 regional intelligence report.

            Identify:

            1. Business opportunities.
            2. Business risks.
            3. Relevant business sectors.
            4. Regional demand signals.
            5. Practical business recommendations.
            6. Agricultural business implications.

            Focus on:

            Andhra Pradesh,
            Telangana,
            Tamil Nadu,
            Kerala,
            Karnataka.

            IMPORTANT RULES:

            - Use only supplied evidence.
            - Never invent market statistics.
            - Do not treat predictions as confirmed facts.
            - Clearly distinguish opportunities from evidence.
            - Explain the region connected to each opportunity.
            - Mention evidence limitations.
            - Do not assume every region has sufficient evidence.

            Return valid JSON only.

            Use this structure:

            {{
                "festival": "Sankranthi and Pongal 2027",
                "business_outlook": "...",
                "opportunities": [
                    {{
                        "region": "...",
                        "state": "...",
                        "business_sector": "...",
                        "opportunity": "...",
                        "supporting_evidence": [],
                        "confidence": "high/medium/low"
                    }}
                ],
                "business_risks": [
                    {{
                        "region": "...",
                        "state": "...",
                        "risk": "...",
                        "potential_impact": "...",
                        "suggested_action": "..."
                    }}
                ],
                "sector_insights": [],
                "regional_recommendations": [],
                "evidence_limitations": []
            }}
            """
        ),

        (
            "human",
            """
            Analyze the following regional intelligence report:

            {report}

            Return the requested JSON report.
            """
        )

    ])


# -----------------------------------
# RUN BUSINESS ANALYSIS
# -----------------------------------

def run_analysis(model, report):

    prompt = create_business_prompt()

    chain = prompt | model

    response = chain.invoke({

        "report": json.dumps(
            report,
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

                if isinstance(block.get("text"), str):
                    text_parts.append(block["text"])

        return "\n".join(text_parts)

    raise TypeError("Unexpected Gemini response format")


# -----------------------------------
# VALIDATE BUSINESS REPORT
# -----------------------------------

def validate_response(response_text):

    cleaned = response_text.strip()

    if cleaned.startswith("```"):

        cleaned = cleaned.replace("```json", "", 1)

        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]

    report = json.loads(cleaned.strip())

    required_fields = [
        "festival",
        "business_outlook",
        "opportunities",
        "business_risks",
        "sector_insights",
        "regional_recommendations",
        "evidence_limitations"
    ]

    for field in required_fields:

        if field not in report:
            raise ValueError(
                f"Missing field: {field}"
            )

    if not isinstance(report["opportunities"], list):
        raise ValueError("Opportunities must be a list")

    if not isinstance(report["business_risks"], list):
        raise ValueError("Business risks must be a list")

    return report


# -----------------------------------
# SAVE BUSINESS REPORT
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

    print("     BUSINESS OPPORTUNITY INTELLIGENCE ENGINE")

    print("=" * 55)

    try:

        regional_report = load_report()

        print("\nRegional intelligence loaded.")

        print("Connecting to Gemini through LangChain...")

        model = create_model()

        print("Analyzing business opportunities and risks...")

        response = run_analysis(
            model,
            regional_report
        )

        business_report = validate_response(response)

        save_report(business_report)

        print("\n" + "=" * 55)

        print("BUSINESS INTELLIGENCE SUMMARY")

        print("=" * 55)

        print(
            "Festival:",
            business_report["festival"]
        )

        print(
            "Business opportunities:",
            len(business_report["opportunities"])
        )

        print(
            "Business risks:",
            len(business_report["business_risks"])
        )

        print(
            "Regional recommendations:",
            len(business_report["regional_recommendations"])
        )

        print(
            "\nOutput saved to:",
            OUTPUT_FILE.name
        )

        print("\nBusiness intelligence completed successfully!")

    except FileNotFoundError as error:

        print("Required file not found:", error)

    except json.JSONDecodeError as error:

        print("Invalid JSON response:", error)

    except ValueError as error:

        print("Validation failed:", error)

    except Exception as error:

        print("Business analysis failed:", error)


if __name__ == "__main__":

    main()
