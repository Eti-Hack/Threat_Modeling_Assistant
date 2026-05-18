from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.models.threat import ThreatFramework
from app.services import threat_modeler
from app.utils.session_store import get_session, save_session

router = APIRouter()


class GenerateRequest(BaseModel):
    framework: ThreatFramework = ThreatFramework.STRIDE
    answers: dict[str, str] = {}
    language: str = "fr"


@router.post("/session/{session_id}/generate")
async def generate_threat_model(session_id: str, body: GenerateRequest):
    """Trigger threat model generation for an existing session."""
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")

    session.app_context.answers = body.answers
    session.status = "generating"
    save_session(session)

    try:
        model = await threat_modeler.generate_threat_model(session.app_context, body.framework, lang=body.language)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"LLM error: {exc}") from exc

    session.threat_model = model
    session.status = "done"
    save_session(session)

    return model.model_dump()
