
# Procurement Insight Assistant

An AI-powered supplier intelligence assistant that answers natural-language procurement questions using structured supplier data, Python-based analysis, FastAPI, and Google's Gemini API.

The application retrieves relevant supplier records from a CSV dataset, performs calculations using Pandas, and uses Gemini to generate natural-language responses grounded in the retrieved information.

## 1. Problem Statement

Procurement teams work with supplier information such as:

- Supplier names
- Product categories
- Geographical regions
- Risk scores
- Price indices
- Contract end dates
- Supplier notes

Manually searching and analyzing this information can be time-consuming.

The Procurement Insight Assistant provides a natural-language interface through a REST API, allowing users to ask questions and receive answers based on the available supplier dataset.

## 2. Key Features

- Natural-language supplier queries
- Supplier filtering by region and category
- Risk score and price index analysis
- Supplier ranking and comparison
- Statistical calculations and aggregations
- Contract expiry analysis
- Identification of missing contract dates
- Source record identification
- Handling of unsupported and unanswerable questions

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| API Framework | FastAPI |
| Data Processing | Pandas |
| Data Ingestion | Python CSV |
| Language Model | Google Gemini |
| Gemini Integration | Google Gen AI SDK |
| Configuration | Python dotenv |
| Data Source | CSV |

## 4. System Architecture

The application follows a structured retrieval approach.

```text
              User
               |
               v
       Natural Language Question
               |
               v
          FastAPI /ask
               |
               v
       Question Validation
               |
               v
       Structured Retrieval
               |
               v
       Supplier CSV Dataset
               |
               v
       Python / Pandas Analysis
               |
               v
       Retrieved Supplier Records
       + Calculated Results
               |
               v
            Gemini API
               |
               v
       Grounded Natural Language Answer
               |
               v
       Answer + Source Record IDs
```

The retrieval layer checks whether the question can be handled using the available dataset. Questions identified as unsupported or requiring clarification are handled before answer generation.

## 5. Retrieval Approach

This project uses structured retrieval instead of an embedding-based vector database.

The supplier dataset contains a relatively small number of records with clearly defined fields. Pandas provides an effective way to filter records, perform calculations, rank suppliers, and analyze contract dates.

The retrieval layer identifies relevant supplier records based on supported query conditions.

Python performs factual numerical operations, while Gemini generates natural-language explanations using the retrieved records and calculated results.

This approach was selected because it is suitable for structured procurement data and makes numerical results easier to verify.

## 6. Project Structure

```text
procurement-insight-assistant/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   │
│   ├── data/
│   │   └── suppliers.csv
│   │
│   ├── ingestion/
│   │   ├── __init__.py
│   │   └── data_loader.py
│   │
│   ├── retrieval/
│   │   ├── __init__.py
│   │   └── retriever.py
│   │
│   └── llm/
│       ├── __init__.py
│       └── gemini_service.py
│
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
└── architecture.png
```

## 7. Installation and Setup

### Prerequisites

- Python 3.10 or later
- Google Gemini API key

### Step 1: Clone the repository

```bash
git clone <your-github-repository-url>
cd procurement-insight-assistant
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

Add your Gemini API key:

```env
GEMINI_API_KEY=your_actual_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
```

Replace the placeholder with your own API key.

Never commit the `.env` file to GitHub.

### Step 5: Run the application

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## 8. API Usage

### POST /ask

Accepts a natural-language question and returns an answer with source record IDs.

Example request:

```json
{
  "question": "Which suppliers in APAC have a risk score above 7?"
}
```

Example response structure:

```json
{
  "status": "success",
  "question": "Which suppliers in APAC have a risk score above 7?",
  "answer": "The matching suppliers are ...",
  "sources": ["SUP-001", "SUP-005"]
}
```

The example response illustrates the response structure. Actual results depend on the supplier dataset.

### GET /

Returns application information.

### GET /health

Checks application health and dataset loading.

### GET /suppliers/summary

Returns basic supplier dataset statistics.

## 9. Handling Unanswerable Questions

The assistant is designed to answer questions using the information available in the supplier dataset.

The dataset contains supplier names, categories, regions, risk scores, price indices, contract end dates, and notes.

It does not contain fields such as:

- Annual revenue
- Customer satisfaction
- Actual purchasing costs
- Numerical delivery performance
- Supplier employee information

Questions requiring unavailable information should be identified rather than answered using assumptions.

The application also uses retrieved supplier records and source IDs to make responses traceable.

## 10. Handling Ambiguous Contract Date Ranges

Contract end dates can be incomplete, and the dataset may not cover every requested time period.

The application uses the current date as the reference point for relative contract-expiry queries, such as the next three or six months.

The following policy is used:

- Only suppliers with recorded contract end dates are considered for expiry calculations.
- Missing contract dates are not automatically treated as expired.
- Missing dates remain identifiable through a separate query.
- The application should not infer contract dates outside the supplied dataset.
- Results should be interpreted within the date coverage available in the dataset.

This approach avoids making unsupported assumptions about suppliers with incomplete contract information.

## 11. Evaluation

The application was manually evaluated using 25 representative questions covering:

- Basic supplier filtering
- Supplier ranking
- Statistical analysis
- Contract expiry
- Supplier comparison
- Unanswerable questions

In the initial evaluation, 22 out of 25 questions produced correct answers.

**Observed test result: 88% (22/25).**

This result represents the manually tested question set and is not a general accuracy guarantee.

## 12. Future Improvements

With additional development time, the following improvements could be explored:

- More flexible natural-language query interpretation
- Semantic retrieval using embeddings and a vector database
- Improved handling of calendar-year contract queries
- More advanced multi-condition filtering and comparisons
- Automated evaluation using a larger question set
- Stronger response validation and hallucination checks
- Support for larger supplier datasets

## 13. AI Tools Disclosure

ChatGPT was used as an AI-assisted development tool for project planning, code generation, debugging guidance, and documentation.

Google Gemini is integrated into the application for natural-language answer generation using retrieved supplier information.

The application logic, retrieval approach, and generated responses were reviewed and tested during development.

## 14. Conclusion

The Procurement Insight Assistant demonstrates how structured supplier data, Python-based analytics, FastAPI, and a large language model can be combined to build a procurement question-answering service.

The solution focuses on data-grounded responses, traceable source records, and transparent handling of unavailable information.


Demo Video

Watch the working demonstration of the Procurement Insight Assistant:

"▶ Watch Project Demo" (https://drive.google.com/file/d/1pCL6Q41me5Tv6PXE5FXFHm4SYCRgovi0/view?usp=sharing)
