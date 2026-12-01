# Prudentia AI 
AI-powered financial document intelligence system built with FastAPI and RAG (ChromaDB + Groq LLM). Analyzes bank statements, loans, and investment reports to generate plain English risk scores and advisory reports, grounded in source text to prevent hallucination. Includes an interactive Streamlit dashboard for visualization.

## How to Run
1. Clone the repo
2. Install dependencies: `pip install -r requirements.txt`
3. Add your `GROQ_API_KEY` to a `.env` file.
4. Run Backend: `uvicorn main:app --reload`
5. Run Frontend: `streamlit run dashboard.py`
