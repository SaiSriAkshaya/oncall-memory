from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel

from . import agent, llm

app = FastAPI(title="On-call Memory")
STATIC = Path(__file__).parent / "static"


class Alert(BaseModel):
    alert: str


class Outcome(BaseModel):
    service: str
    alert: str
    root_cause: str
    fix: str
    worked: bool


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


@app.get("/api/status")
def status():
    return {"memory": agent.memory.name, "llm": llm.available(), "stored": agent.memory.count()}


@app.post("/api/seed")
def seed():
    return {"seeded": agent.seed()}


@app.post("/api/triage")
def triage(body: Alert):
    return agent.triage(body.alert)


@app.post("/api/outcome")
def outcome(body: Outcome):
    return {"retained": agent.log_outcome(**body.model_dump())}


@app.get("/api/insights")
def insights():
    return {"insights": agent.insights()}
