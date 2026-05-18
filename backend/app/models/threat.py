from pydantic import BaseModel, Field
from enum import Enum


class ThreatFramework(str, Enum):
    STRIDE = "STRIDE"
    LINDDUN = "LINDDUN"


class RiskLevel(str, Enum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class ThreatEntry(BaseModel):
    id: str
    category: str
    asset: str
    actor: str
    attack: str
    impact: str
    likelihood: str
    risk_score: int
    masvs_controls: list[str] = Field(default_factory=list)


class RiskEntry(BaseModel):
    threat_id: str
    risk: str
    score: int
    priority: str
    mitigation: str
    masvs_ref: str


class ThreatModel(BaseModel):
    framework: ThreatFramework
    threats: list[ThreatEntry] = Field(default_factory=list)
    risk_register: list[RiskEntry] = Field(default_factory=list)
