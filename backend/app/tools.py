from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Dict, List

from langchain_core.tools import tool

REQUIRED_FIELDS = [
    "hcp_name",
    "interaction_type",
    "date",
    "time",
    "topics_discussed",
    "sentiment",
]


def _merge_list(existing: List[str], incoming: List[str]) -> List[str]:
    merged = list(existing)
    for item in incoming:
        if item and item not in merged:
            merged.append(item)
    return merged


def _normalize_date(raw: str, fallback: str) -> str:
    value = (raw or "").strip().lower()
    if not value:
        return fallback
    if value == "today":
        return datetime.now().date().isoformat()
    if value == "tomorrow":
        return (datetime.now().date() + timedelta(days=1)).isoformat()
    return raw


def _normalize_time(raw: str, fallback: str) -> str:
    value = (raw or "").strip().lower()
    if not value:
        if fallback:
            return fallback
        return datetime.now().strftime("%H:%M")
    for fmt in ("%H:%M", "%I:%M %p", "%I:%M%p"):
        try:
            return datetime.strptime(value.upper(), fmt).strftime("%H:%M")
        except ValueError:
            continue
    return raw


def _normalize_interaction_type(raw: str, fallback: str) -> str:
    """Normalize interaction type to valid values."""
    value = (raw or "").strip().lower()
    if not value:
        return fallback
    
    # Map common variations to valid types
    type_map = {
        "meeting": "Meeting",
        "meet": "Meeting",
        "call": "Call",
        "phone": "Call",
        "telephone": "Call",
        "email": "Email",
        "mail": "Email",
        "conference": "Conference",
        "conf": "Conference",
    }
    
    return type_map.get(value, raw.capitalize())


def _to_list(value):
    """Convert value to list, handling strings and 'none' values."""
    if isinstance(value, list):
        return value
    if isinstance(value, str) and value.strip() and value.lower() != "none":
        return [value]
    return []


def _empty_form_data() -> Dict[str, Any]:
    return {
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


@tool
def log_interaction(
    current_form: Dict[str, Any],
    hcp_name: str = "",
    interaction_type: str = "",
    date: str = "",
    time: str = "",
    attendees: List[str] | None = None,
    topics_discussed: str = "",
    materials_shared: List[str] | None = None,
    samples_distributed: List[str] | None = None,
    sentiment: str = "",
    outcomes: str = "",
    follow_up_actions: str = "",
) -> Dict[str, Any]:
    """Create or enrich the interaction form from a natural language interaction summary.
    
    Args:
        current_form: The current form data state
        hcp_name: Name of the healthcare professional
        interaction_type: Type of interaction (e.g., "meeting", "call", "email")
        date: Date of interaction (use "today" for current date)
        time: Time of interaction (e.g., "14:30" or "2:30 PM")
        attendees: List of attendee names - must be an array, not a string
        topics_discussed: Summary of topics discussed
        materials_shared: List of materials shared - must be an array, not a string. Use empty array [] if none.
        samples_distributed: List of samples distributed - must be an array, not a string. Use empty array [] if none.
        sentiment: Sentiment of interaction (positive, neutral, negative)
        outcomes: Outcomes from the interaction
        follow_up_actions: Follow-up actions needed
    """
    attendees = _to_list(attendees)
    materials_shared = _to_list(materials_shared)
    samples_distributed = _to_list(samples_distributed)

    next_form = dict(current_form)
    normalized_date = _normalize_date(date, next_form.get("date", ""))
    normalized_time = _normalize_time(time, next_form.get("time", ""))
    normalized_interaction_type = _normalize_interaction_type(interaction_type, next_form.get("interaction_type", ""))
    next_form.update(
        {
            "hcp_name": hcp_name or next_form.get("hcp_name", ""),
            "interaction_type": normalized_interaction_type,
            "date": normalized_date,
            "time": normalized_time,
            "topics_discussed": topics_discussed or next_form.get("topics_discussed", ""),
            "sentiment": sentiment or next_form.get("sentiment", "neutral"),
            "outcomes": outcomes or next_form.get("outcomes", ""),
            "follow_up_actions": follow_up_actions or next_form.get("follow_up_actions", ""),
        }
    )
    next_form["attendees"] = _merge_list(next_form.get("attendees", []), attendees)
    next_form["materials_shared"] = _merge_list(next_form.get("materials_shared", []), materials_shared)
    next_form["samples_distributed"] = _merge_list(
        next_form.get("samples_distributed", []), samples_distributed
    )
    return {"form_data": next_form, "tool": "log_interaction"}


@tool
def edit_interaction(
    current_form: Dict[str, Any],
    fields_to_update: Dict[str, Any],
) -> Dict[str, Any]:
    """Update only specified fields in an existing interaction form.
    
    Args:
        current_form: The current form data state
        fields_to_update: Dictionary of field names to new values
    """
    next_form = dict(current_form)
    for key, value in fields_to_update.items():
        if key not in next_form:
            continue
        # Normalize interaction_type if it's being updated
        if key == "interaction_type" and isinstance(value, str):
            next_form[key] = _normalize_interaction_type(value, next_form.get("interaction_type", ""))
        else:
            next_form[key] = value
    return {"form_data": next_form, "tool": "edit_interaction"}


@tool
def add_material_or_sample(
    current_form: Dict[str, Any],
    materials: List[str] | None = None,
    samples: List[str] | None = None,
) -> Dict[str, Any]:
    """Add distributed materials and/or samples to the interaction."""
    materials = materials or []
    samples = samples or []
    next_form = dict(current_form)
    next_form["materials_shared"] = _merge_list(next_form.get("materials_shared", []), materials)
    next_form["samples_distributed"] = _merge_list(next_form.get("samples_distributed", []), samples)
    return {"form_data": next_form, "tool": "add_material_or_sample"}


@tool
def set_outcomes_and_followups(
    current_form: Dict[str, Any],
    outcomes: str = "",
    follow_up_actions: str = "",
) -> Dict[str, Any]:
    """Set outcomes and next steps from user instructions."""
    next_form = dict(current_form)
    if outcomes:
        next_form["outcomes"] = outcomes
    if follow_up_actions:
        next_form["follow_up_actions"] = follow_up_actions
    return {"form_data": next_form, "tool": "set_outcomes_and_followups"}


@tool
def suggest_follow_up_actions(
    current_form: Dict[str, Any],
    suggestions: List[str] | None = None,
) -> Dict[str, Any]:
    """Write AI-suggested follow-up tasks to the follow_up_actions field."""
    suggestions = suggestions or []
    next_form = dict(current_form)
    suggestion_text = "\n".join([f"- {s}" for s in suggestions if s])
    if suggestion_text:
        previous = next_form.get("follow_up_actions", "")
        next_form["follow_up_actions"] = (
            f"{previous}\n{suggestion_text}".strip() if previous else suggestion_text
        )
    return {"form_data": next_form, "tool": "suggest_follow_up_actions"}


def run_validate_interaction(current_form: Dict[str, Any]) -> Dict[str, Any]:
    missing_fields: List[str] = []
    for field in REQUIRED_FIELDS:
        value = current_form.get(field)
        if isinstance(value, str) and not value.strip():
            missing_fields.append(field)
        elif value is None:
            missing_fields.append(field)
    is_complete = len(missing_fields) == 0
    return {
        "form_data": current_form,
        "tool": "validate_interaction",
        "is_complete": is_complete,
        "missing_fields": missing_fields,
    }


def run_clear_form() -> Dict[str, Any]:
    return {"form_data": _empty_form_data(), "tool": "clear_form"}


@tool
def validate_interaction() -> Dict[str, Any]:
    """Check whether all mandatory fields are filled in the current interaction form."""
    return {"tool": "validate_interaction"}


@tool
def clear_form() -> Dict[str, Any]:
    """Clear everything and reset the interaction form to defaults."""
    return {"tool": "clear_form"}


TOOLS = [
    log_interaction,
    edit_interaction,
    add_material_or_sample,
    set_outcomes_and_followups,
    suggest_follow_up_actions,
    validate_interaction,
    clear_form,
]
