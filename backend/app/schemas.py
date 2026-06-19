"""Pydantic schemas for request/response validation."""
from __future__ import annotations

from datetime import datetime

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, field_validator


class ShortenRequest(BaseModel):
    """Request body for creating a short link."""

    url: AnyHttpUrl

    @field_validator("url")
    @classmethod
    def _coerce(cls, v: AnyHttpUrl) -> AnyHttpUrl:
        return v


class ShortenResponse(BaseModel):
    """Response returned after shortening a URL."""

    code: str
    short_url: str
    original_url: str


class LinkOut(BaseModel):
    """A link with its aggregate click count, used by the dashboard list."""

    model_config = ConfigDict(from_attributes=True)

    code: str
    original_url: str
    created_at: datetime
    clicks: int


class TimeSeriesPoint(BaseModel):
    """A single bucket in a clicks-over-time series."""

    date: str
    clicks: int


class StatsResponse(BaseModel):
    """Click statistics for a single link."""

    code: str
    original_url: str
    total_clicks: int
    series: list[TimeSeriesPoint]
