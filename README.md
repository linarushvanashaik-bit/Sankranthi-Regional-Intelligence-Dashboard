# 🌾 Sankranthi Regional Intelligence Dashboard

### AI-Powered Cultural, Business and Agricultural Sentiment Analysis

## 📌 Project Overview

Sankranthi Regional Intelligence is an AI-powered regional intelligence application designed to analyze cultural trends, business sentiment and agricultural-related information surrounding the upcoming Sankranthi/Pongal festival in 2027.

The project focuses on five South Indian states:

- Andhra Pradesh
- Telangana
- Tamil Nadu
- Kerala
- Karnataka

It combines evidence collection, evidence evaluation, AI-powered sentiment analysis and business intelligence to generate structured regional insights.

The results are presented through an interactive Streamlit dashboard.

## 🎯 Project Objectives

- Identify important festival-related business regions.
- Analyze cultural and consumer sentiment.
- Understand regional business opportunities.
- Explore agricultural and harvesting-related information where sufficient evidence is available.
- Generate structured JSON intelligence reports.
- Present regional insights through an interactive dashboard.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core application development |
| LangChain | LLM integration and orchestration |
| Google Gemini | AI-powered sentiment and intelligence analysis |
| Streamlit | Interactive dashboard development |
| JSON | Structured configuration and report storage |
| Pandas | Data handling and analysis |
| Matplotlib / Plotly | Visualizations, where used |
| python-dotenv | Environment variable management |

## 🏗️ Project Workflow

1. **Regional Configuration:** Define target states and candidate business regions.
2. **Evidence Collection:** Gather relevant festival-related information.
3. **Evidence Evaluation:** Assess the relevance and quality of collected evidence.
4. **Sentiment Analysis:** Use Google Gemini through LangChain to analyze cultural, business and agricultural sentiment.
5. **Business Intelligence:** Identify regional business insights and opportunities.
6. **Report Consolidation:** Combine regional analysis into structured JSON outputs.
7. **Quality Validation:** Validate report structure and required fields.
8. **Dashboard Visualization:** Display intelligence through an interactive Streamlit application.

## 📊 Dashboard Features

- Regional intelligence overview.
- State-wise business insights.
- Cultural and business sentiment analysis.
- Regional comparisons.
- Interactive visualizations.
- Structured report presentation.

*Dashboard features should be updated to match the final implemented interface.*

## 📁 Project Structure

```text
Sankranthi_Regional_Intelligence/
│
├── app.py
├── main.py
├── collect_evidence.py
├── evaluate_evidence.py
├── analyze_sentiment.py
├── business_intelligence.py
├── consolidate_report.py
├── final_report.py
├── source_coverage.py
├── quality_check.py
│
├── config.json
├── regions.json
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── outputs/
│   └── Generated JSON reports
│
└── screenshots/
    └── Dashboard screenshots
```

*Adjust this structure to reflect the actual files and folders in the repository.*

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Sankranthi_Regional_Intelligence
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
```

### 3. Activate the environment

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the API key

Create a `.env` file in the project root and add your Google Gemini API key using the environment variable name expected by the application.

Example:

```text
GOOGLE_API_KEY=your_api_key_here
```

Never upload the actual `.env` file to GitHub.

### 6. Execute the application

Run the regional configuration validation:

```bash
python main.py
```

Launch the Streamlit dashboard:

```bash
streamlit run app.py
```

Run the remaining analysis scripts in the order specified by the project's actual execution workflow.

## 📂 Output

The application generates structured JSON reports containing regional intelligence and sentiment analysis.

These outputs can be used for further analysis and visualization through the Streamlit dashboard.

## 🧪 Testing and Validation

The project includes automated quality checks.

A total of 34 validation tests passed during the project evaluation preparation.

These tests validate report structure and required fields. They do not independently establish the factual accuracy of every AI-generated conclusion.

## ⚠️ Limitations

- AI-generated conclusions depend on the relevance and quality of available evidence.
- Regional insights may vary depending on source availability.
- Agricultural evidence was limited in the available dataset, so agricultural conclusions should be interpreted cautiously.
- Sentiment analysis represents model-generated interpretations of collected evidence, not a verified prediction of actual consumer behaviour.

## 🚀 Future Enhancements

- Expand reliable regional news and agricultural data sources.
- Improve evidence coverage and source verification.
- Introduce historical sentiment comparisons.
- Add more detailed regional business opportunity analysis.
- Improve dashboard reporting and forecasting capabilities.

## 👩‍💻 Project Information

**Project:** Sankranthi Regional Intelligence Dashboard (2027)

**Domain:** Artificial Intelligence, Natural Language Processing and Business Intelligence

**Core Technologies:** Python, LangChain, Google Gemini and Streamlit

---

*Developed as an AI-powered regional intelligence application for Sankranthi/Pongal 2027.*
