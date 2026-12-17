
import re

from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, Field, field_validator


class ResourceOperation(str, Enum):
    ACCESSES = "ACCESSES"
    MUTATES = "MUTATES"


class ProcessEvent(BaseModel):

    trace_id: str = Field(min_length=1)

    timestamp: datetime

    actor_urn: str

    system_urn: str

    action: str = Field(min_length=1)

    resource_urn: str | None = None

    operation: ResourceOperation | None = None

    duration_ms: float = Field(ge=0)

    step_index: int | None = Field(
        default=None,
        ge=0
    )

    @field_validator("timestamp")
    @classmethod
    def validate_timestamp(cls, value):

        if value.tzinfo is None:
            value = value.replace(
                tzinfo=timezone.utc
            )

        return value.astimezone(timezone.utc)

    @field_validator("actor_urn")
    @classmethod
    def validate_actor_urn(cls, value):

        if not re.fullmatch(
            r"urn:actor:[a-zA-Z0-9_.-]+",
            value
        ):
            raise ValueError("Invalid actor URN")

        return value

    @field_validator("system_urn")
    @classmethod
    def validate_system_urn(cls, value):

        if not re.fullmatch(
            r"urn:system:[a-zA-Z0-9_.-]+",
            value
        ):
            raise ValueError("Invalid system URN")

        return value

    @field_validator("resource_urn")
    @classmethod
    def validate_resource_urn(cls, value):

        if value is None:
            return value

        if not re.fullmatch(
            r"urn:resource:[a-zA-Z0-9_.-]+:"
            r"[a-zA-Z0-9_.-]+:[a-zA-Z0-9_.-]+",
            value
        ):
            raise ValueError("Invalid resource URN")

        return value


class ProcessEventBatch(BaseModel):

    events: list[ProcessEvent] = Field(
        min_length=1
    )
