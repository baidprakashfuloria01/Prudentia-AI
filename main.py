from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uuid
import ingest
import rag_engine
import llm_engine
import risk_engine
import database

app = FastAPI()

# Enable CORS so your frontend and backend can talk smoothly
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the Database when the backend starts
@app.on_event("startup")
def startup_event():
    database.init_db()
    print("--- Database Initialized ---")

@app.get("/")
def home():
    return {"status": "Backend is active. Awaiting analysis requests."}

@app.post("/analyze")
async def analyze_document(
    document_type: str = Form(...), 
    file: UploadFile = File(...),
    username: str = Form("guest") # Accepts username from Streamlit
):
    print(f"--- DEBUG: Analysis request from User: {username} for {document_type} ---")
    session_id = str(uuid.uuid4())[:8]
    
    try:
        # Read the uploaded file
        content = await file.read()
        
        # 1. Text Extraction
        text = ingest.load_document(file.filename, content)
        if not text:
            raise ValueError("Could not extract text from the provided file.")
        
        # 2. Chunking & Indexing
        chunks = ingest.chunk_text(text)
        rag_engine.index_chunks(session_id, chunks)
        
        # 3. Context Retrieval (finding the most relevant parts for the LLM)
        relevant_context = rag_engine.query(session_id, "Find financial risks, penalties, and summary figures")
        context_str = "\n".join(relevant_context)
        
        # 4. Risk Scoring (Logic-based)
        risk_score = risk_engine.calculate_risk(text)
        
        # 5. Advisory Report Generation (Groq LLM)
        print("--- DEBUG: Generating report via Groq ---")
        report = llm_engine.analyze_with_groq(context_str, document_type)
        
        # 6. Save to History (Persistence)
        database.add_history(username, document_type, risk_score, report)
        print(f"--- DEBUG: History saved for {username} ---")

        return {
            "risk_score": risk_score,
            "report": report,
            "session_id": session_id
        }
        
    except Exception as e:
        print(f"!!! BACKEND ERROR: {str(e)}")
        return JSONResponse(
            status_code=500, 
            content={"message": f"Backend Error: {str(e)}"}
        )

@app.get("/history/{username}")
def get_user_history(username: str):
    """Retrieves all past analyses for a specific user."""
    try:
        data = database.get_history(username)
        # Format the database results into a clean list for the UI
        history_list = []
        for row in data:
            history_list.append({
                "timestamp": row[0],
                "doc_type": row[1],
                "risk_score": row[2],
                "report": row[3]
            })
        return history_list
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
