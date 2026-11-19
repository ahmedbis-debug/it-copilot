import os

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import store
import tickets
from agent import run_agent
from ocr import extract_text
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
    data = await file.read()
    name = file.filename
    if name.lower().endswith((".md", ".txt")):
        text = data.decode("utf-8")
    elif name.lower().endswith((".pdf", ".png", ".jpg", ".jpeg")):
        text = extract_text(data)  # OCR in Azure Document Intelligence
    else:
        raise HTTPException(status_code=400, detail="Use .md, .txt, .pdf, .png or .jpg")
    return {"name": name, "chunks": store.add_document(name, text)}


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