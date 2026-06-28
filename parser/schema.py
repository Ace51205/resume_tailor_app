"""Pydantic schemas for structured resume output."""

from __future__ import annotations

from pydantic import BaseModel, Field, field_validator


class ExperienceEntry(BaseModel):
    company: str = ""
    title: str = ""
    start_date: str = ""
    end_date: str = ""
    bullets: list[str] = Field(default_factory=list)

    @field_validator("bullets", mode="before")
    @classmethod
    def coerce_bullets(cls, value: object) -> list[str]:
        if value is None:
            return []
        if isinstance(value, str):
            return [value.strip()] if value.strip() else []
        return [str(item).strip() for item in value if str(item).strip()]


class ResumeSchema(BaseModel):
    name: str = ""
    experience: list[ExperienceEntry] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)

    @field_validator("skills", "education", "projects", mode="before")
    @classmethod
    def coerce_string_list(cls, value: object) -> list[str]:
        if value is None:
            return []
        if isinstance(value, str):
            parts = [part.strip() for part in value.replace(";", ",").split(",")]
            return [part for part in parts if part]
        result: list[str] = []
        for item in value:
            if isinstance(item, dict):
                name = item.get("name") or item.get("title") or item.get("institution") or ""
                desc = item.get("description") or item.get("degree") or ""
                line = f"{name}: {desc}".strip(": ") if name or desc else str(item)
                if line:
                    result.append(line)
            elif str(item).strip():
                result.append(str(item).strip())
        return result

    def to_output_dict(self) -> dict:
        return self.model_dump()
