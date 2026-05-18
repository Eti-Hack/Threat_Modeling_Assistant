from pydantic import BaseModel, Field


class AppContext(BaseModel):
    package_name: str = ""
    version: str = ""
    permissions: list[str] = Field(default_factory=list)
    exported_activities: list[str] = Field(default_factory=list)
    exported_services: list[str] = Field(default_factory=list)
    exported_receivers: list[str] = Field(default_factory=list)
    exported_providers: list[str] = Field(default_factory=list)
    endpoints: list[str] = Field(default_factory=list)
    description: str = ""
    answers: dict[str, str] = Field(default_factory=dict)
