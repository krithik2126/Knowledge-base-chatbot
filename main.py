# backend/main.py

from fastapi import FastAPI, Depends, Body
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from . import auth, middleware
from .database import init_db, get_db
from .models import SearchHistory
from .rag_pipeline import get_answer

# Initialize database tables (create if not exists)
init_db()

app = FastAPI()

# Include authentication routes (register/login)
app.include_router(auth.router)

# Setup CORS middleware (allow all origins for dev; restrict for prod)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # CHANGE in production!
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/history")
def get_history(
    user=Depends(middleware.get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get conversation history for the logged-in user.
    """
    return db.query(SearchHistory).filter(SearchHistory.user_id == user.id).all()

@app.post("/chat")
def chat_endpoint(
    data: dict = Body(...),            # JSON payload with {"message": "..."}
    user=Depends(middleware.get_current_user),
    db: Session = Depends(get_db)
):
    """
    Process user query via RAG pipeline and save conversation history.
    """
    message = data.get("message")
    if not message:
        return {"response": "No message received."}

    # Get answer from your RAG + LLM pipeline
    answer = get_answer(message)

    # Save question and response to DB for this user
    history = SearchHistory(user_id=user.id, query=message, response=answer)
    db.add(history)
    db.commit()

    return {"response": answer}
