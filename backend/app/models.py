from __future__ import annotations

from typing import List, Literal

from pydantic import BaseModel, Field


Sentiment = Literal["positive", "neutral", "negative"]


class InteractionFormData(BaseModel):
    hcp_name: str = ""
    interaction_type: str = "Meeting"
    date: str = ""
    time: str = ""
    attendees: List[str] = Field(default_factory=list)
    topics_discussed: str = ""
    materials_shared: List[str] = Field(default_factory=list)
    samples_distributed: List[str] = Field(default_factory=list)
    sentiment: Sentiment = "neutral"
    outcomes: str = ""
    follow_up_actions: str = ""


class ChatRequest(BaseModel):
    message: str
    form_data: InteractionFormData


class ChatResponse(BaseModel):
    assistant_message: str
    form_data: InteractionFormData


class LatestInteractionResponse(BaseModel):
    form_data: InteractionFormData
