import os

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import store
import tickets
from agent import run_agent
from rag import answer

app = FastAPI(title="IT Support Copilot")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)


class Question(BaseModel):
    question: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/documents")
def list_documents():
    return {"documents": store.list_documents()}


@app.post("/documents")
async def upload_document(file: UploadFile):
    if not file.filename.lower().endswith((".md", ".txt")):
        raise HTTPException(status_code=400, detail="Only .md and .txt files for now")
    text = (await file.read()).decode("utf-8")
    return {"name": file.filename, "chunks": store.add_document(file.filename, text)}


@app.delete("/documents/{name}")
def delete_document(name: str):
    if name not in store.list_documents():
        raise HTTPException(status_code=404, detail="No document with that name")
    store.delete_document(name)
    return {"deleted": name}


@app.post("/chat")
def chat(body: Question):
    return answer(body.question)


@app.post("/agent")
def agent_chat(body: Question):
    return {"answer": run_agent(body.question), "sources": []}


@app.get("/tickets")
def get_tickets():
    return {"tickets": tickets.list_tickets()}


@app.delete("/tickets/{ticket_id}")
def remove_ticket(ticket_id: str):
    if not tickets.delete_ticket(ticket_id):
        raise HTTPException(status_code=404, detail="No ticket with that id")
    return {"deleted": ticket_id}