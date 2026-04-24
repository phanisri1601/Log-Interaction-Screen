from __future__ import annotations

from typing import Any, Dict

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db_models import InteractionSnapshot


def save_interaction_snapshot(db: Session, form_data: Dict[str, Any]) -> InteractionSnapshot:
    snapshot = InteractionSnapshot(form_data=form_data)
    db.add(snapshot)
    db.commit()
    db.refresh(snapshot)
    return snapshot


def get_latest_interaction_snapshot(db: Session) -> InteractionSnapshot | None:
    stmt = select(InteractionSnapshot).order_by(InteractionSnapshot.id.desc()).limit(1)
    return db.scalar(stmt)
