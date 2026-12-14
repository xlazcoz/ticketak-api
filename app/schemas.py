"""Pydantic eskemak: sarrera eta irteerako datuak balidatzeko."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .models import TicketPriority, TicketStatus

MAX_TAGS = 5
TAG_MIN_LENGTH = 1
TAG_MAX_LENGTH = 30


def normalize_tags(tags: list[str]) -> list[str]:
    """Etiketak normalizatu eta balidatu.

    Inguruko zuriuneak kentzen dira eta minuskulaz bihurtzen dira.
    Bikoiztuak deduplikatu egiten dira ordena mantenduz (``["bug", "BUG"]``
    → ``["bug"]``). Gehienez 5 etiketa onartzen dira, bakoitzak 1-30
    karaktere izan behar ditu.
    """

    normalized = [tag.strip().lower() for tag in tags]
    deduplicated = list(dict.fromkeys(normalized))

    if len(deduplicated) > MAX_TAGS:
        raise ValueError(f"Gehienez {MAX_TAGS} etiketa onartzen dira")

    for tag in deduplicated:
        if not TAG_MIN_LENGTH <= len(tag) <= TAG_MAX_LENGTH:
            raise ValueError(
                f"Etiketek {TAG_MIN_LENGTH}-{TAG_MAX_LENGTH} karaktere izan behar dituzte"
            )

    return deduplicated


class TicketBase(BaseModel):
    title: str = Field(min_length=3, max_length=120)
    description: str = Field(default="", max_length=2000)
    status: TicketStatus = TicketStatus.open
    priority: TicketPriority = TicketPriority.medium
    assignee: str | None = Field(default=None, max_length=80)
    tags: list[str] = Field(default_factory=list)

    @field_validator("title", "description", mode="before")
    @classmethod
    def strip_text(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("assignee", mode="before")
    @classmethod
    def blank_assignee_to_none(cls, value):
        if isinstance(value, str):
            value = value.strip()
            return value or None
        return value

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, value: list[str]) -> list[str]:
        return normalize_tags(value)


class TicketCreate(TicketBase):
    pass


class TicketUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=120)
    description: str | None = Field(default=None, max_length=2000)
    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    assignee: str | None = Field(default=None, max_length=80)
    tags: list[str] | None = None

    @field_validator("title", "description", mode="before")
    @classmethod
    def strip_text(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("assignee", mode="before")
    @classmethod
    def blank_assignee_to_none(cls, value):
        if isinstance(value, str):
            value = value.strip()
            return value or None
        return value

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return None
        return normalize_tags(value)


class TicketRead(TicketBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
