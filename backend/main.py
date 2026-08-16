from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from chatbot_backend import process_question

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

class ChatRequest(BaseModel):
    question : str
    conversation_id : str | None = None

@app.get("/health")
def health_check():
    return {
        "status":"Backend is running"
    }


@app.post("/api/chat")
def chat(request: ChatRequest):
    return process_question(request.question, request.conversation_id)