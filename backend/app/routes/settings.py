from __future__ import annotations

import json

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import AppSetting, get_db
from app.services.llm_client import llm_client

router = APIRouter()

LLM_SETTINGS_KEY = "llm_config"


class LLMSettingsIn(BaseModel):
    api_key: str | None = None
    base_url: str | None = None
    model: str | None = None


class LLMSettingsOut(BaseModel):
    configured: bool
    model: str | None
    base_url: str | None
    has_custom_key: bool


def _load_into_client(db: Session) -> None:
    row = db.get(AppSetting, LLM_SETTINGS_KEY)
    llm_client.clear_overrides()
    if row and row.value:
        try:
            data = json.loads(row.value)
        except json.JSONDecodeError:
            return
        llm_client.configure(
            api_key=data.get("api_key"), base_url=data.get("base_url"), model=data.get("model")
        )


@router.get("/settings/llm", response_model=LLMSettingsOut)
def get_llm_settings(db: Session = Depends(get_db)):
    row = db.get(AppSetting, LLM_SETTINGS_KEY)
    has_custom = bool(row and row.value)
    return LLMSettingsOut(
        configured=llm_client.is_configured,
        model=llm_client.effective_model,
        base_url=llm_client.effective_base_url,
        has_custom_key=has_custom,
    )


@router.post("/settings/llm", response_model=LLMSettingsOut)
def set_llm_settings(payload: LLMSettingsIn, db: Session = Depends(get_db)):
    stored: dict = {}
    row = db.get(AppSetting, LLM_SETTINGS_KEY)
    if row and row.value:
        try:
            stored = json.loads(row.value)
        except json.JSONDecodeError:
            stored = {}

    if payload.api_key:
        stored["api_key"] = payload.api_key
    if payload.base_url:
        stored["base_url"] = payload.base_url
    if payload.model:
        stored["model"] = payload.model

    if row is None:
        row = AppSetting(key=LLM_SETTINGS_KEY, value=json.dumps(stored))
        db.add(row)
    else:
        row.value = json.dumps(stored)
    db.commit()

    llm_client.configure(
        api_key=payload.api_key, base_url=payload.base_url, model=payload.model
    )
    return get_llm_settings(db)


@router.delete("/settings/llm", response_model=LLMSettingsOut)
def reset_llm_settings(db: Session = Depends(get_db)):
    row = db.get(AppSetting, LLM_SETTINGS_KEY)
    if row:
        db.delete(row)
        db.commit()
    llm_client.clear_overrides()
    return get_llm_settings(db)
