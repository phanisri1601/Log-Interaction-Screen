from __future__ import annotations

import logging
from typing import Any, Dict

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.agent import run_agent
from app.database import Base, engine, get_db
from app.models import ChatRequest, ChatResponse, LatestInteractionResponse
from app.repository import get_latest_interaction_snapshot, save_interaction_snapshot

app = FastAPI(title="AI-First CRM HCP Module API")
logger = logging.getLogger(__name__)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    try:
        Base.metadata.create_all(bind=engine)
    except OperationalError as exc:
        logger.warning("PostgreSQL unavailable on startup, continuing without persistence: %s", exc)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/api/interaction/latest", response_model=LatestInteractionResponse)
def get_latest_interaction(db: Session = Depends(get_db)) -> LatestInteractionResponse:
    try:
        snapshot = get_latest_interaction_snapshot(db)
    except OperationalError:
        snapshot = None
    if snapshot is None:
        empty_form: Dict[str, Any] = {
            "hcp_name": "",
            "interaction_type": "",
            "date": "",
            "time": "",
            "attendees": [],
            "topics_discussed": "",
            "materials_shared": [],
            "samples_distributed": [],
            "sentiment": "neutral",
            "outcomes": "",
            "follow_up_actions": "",
        }
        return LatestInteractionResponse(form_data=empty_form)
    return LatestInteractionResponse(form_data=snapshot.form_data)


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db)) -> ChatResponse:
    result = run_agent(
        user_message=request.message,
        current_form=request.form_data.model_dump(),
    )
    try:
        save_interaction_snapshot(db, result["form_data"])
    except OperationalError as exc:
        logger.warning("Failed to persist interaction snapshot: %s", exc)
    return ChatResponse(
        assistant_message=result["assistant_message"],
        form_data=result["form_data"],
    )
