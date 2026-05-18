from datetime import datetime, timezone
from pydantic import BaseModel, Field
from app.models.app_context import AppContext
from app.models.threat import ThreatModel


class Session(BaseModel):
    session_id: str
    status: str = "uploaded"  # uploaded | extracted | generating | done
    app_context: AppContext = Field(default_factory=AppContext)
    missing_questions: list[str] = Field(default_factory=list)
    threat_model: ThreatModel | None = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
