import json
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from app.utils.session_store import get_session

router = APIRouter()


@router.get("/export/{session_id}")
async def export_session(session_id: str):
    """Download the full threat model as JSON."""
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")
    if not session.threat_model:
        raise HTTPException(status_code=400, detail="No threat model generated for this session.")

    payload = {
        "session_id": session_id,
        "app_context": session.app_context.model_dump(),
        "framework": session.threat_model.framework,
        "threats": [t.model_dump() for t in session.threat_model.threats],
        "risk_register": [r.model_dump() for r in session.threat_model.risk_register],
    }
    filename = f"threat-model-{session_id[:8]}.json"
    return JSONResponse(
        content=payload,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
