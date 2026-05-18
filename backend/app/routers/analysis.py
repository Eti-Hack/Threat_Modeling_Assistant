import os
import uuid
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.config import settings
from app.models.app_context import AppContext
from app.models.session import Session
from app.services import apk_extractor, threat_modeler
from app.utils.session_store import get_session, save_session, delete_session

router = APIRouter()

_MAX_APK_BYTES = 100 * 1024 * 1024  # 100 MB


@router.post("/analyze")
async def analyze(
    description: str = Form(default=""),
    language: str = Form(default="fr"),
    file: UploadFile | None = File(default=None),
):
    """Optional APK upload + description → session_id, extracted context, missing questions."""
    ctx = AppContext(description=description)

    if file is not None:
        if not (file.filename or "").endswith(".apk"):
            raise HTTPException(status_code=400, detail="File must be an APK (.apk).")

        data = await file.read()
        if len(data) == 0:
            raise HTTPException(status_code=400, detail="Empty file.")
        if len(data) > _MAX_APK_BYTES:
            raise HTTPException(status_code=413, detail="APK too large (max 100 MB).")

        tmp_dir = Path(settings.tmp_dir)
        tmp_dir.mkdir(parents=True, exist_ok=True)
        apk_path = tmp_dir / f"{uuid.uuid4()}.apk"
        apk_path.write_bytes(data)

        try:
            ctx = apk_extractor.extract_apk(str(apk_path))
            ctx.description = description
        finally:
            try:
                os.unlink(apk_path)
            except OSError:
                pass

    session_id = str(uuid.uuid4())
    questions = await threat_modeler.generate_missing_questions(ctx, lang=language)

    session = Session(
        session_id=session_id,
        status="extracted",
        app_context=ctx,
        missing_questions=questions,
    )
    save_session(session)

    return {
        "session_id": session_id,
        "app_context": ctx.model_dump(),
        "missing_questions": questions,
    }


@router.get("/session/{session_id}")
async def get_session_route(session_id: str):
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")
    return session.model_dump()


@router.delete("/session/{session_id}")
async def delete_session_route(session_id: str):
    if not delete_session(session_id):
        raise HTTPException(status_code=404, detail="Session not found.")
    return {"deleted": True}
