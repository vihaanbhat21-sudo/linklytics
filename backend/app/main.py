"""LinkLytics FastAPI application.

A URL shortener with click analytics. Submit a long URL to receive a short
code; visiting /{code} redirects to the original URL and records a click.
"""
from __future__ import annotations

import os
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .codes import generate_code
from .database import Base, engine, get_db
from .models import Click, Link
from .schemas import (
    LinkOut,
    ShortenRequest,
    ShortenResponse,
    StatsResponse,
    TimeSeriesPoint,
)

# Base URL used to build absolute short links in responses.
BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")

# Allowed CORS origins (Vite dev server by default).
ALLOWED_ORIGINS = os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173",
).split(",")

@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Create database tables on startup so the app runs out of the box."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="LinkLytics API",
    description="A URL shortener with click analytics.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    """Liveness probe."""
    return {"status": "ok"}


@app.post("/api/shorten", response_model=ShortenResponse)
def shorten(payload: ShortenRequest, db: Session = Depends(get_db)) -> ShortenResponse:
    """Create a short code for a long URL."""
    original_url = str(payload.url)

    # Generate a unique code, retrying on the rare collision.
    code = generate_code()
    while db.scalar(select(Link).where(Link.code == code)) is not None:
        code = generate_code()

    link = Link(code=code, original_url=original_url)
    db.add(link)
    db.commit()
    db.refresh(link)

    return ShortenResponse(
        code=link.code,
        short_url=f"{BASE_URL}/{link.code}",
        original_url=link.original_url,
    )


@app.get("/api/links", response_model=list[LinkOut])
def list_links(db: Session = Depends(get_db)) -> list[LinkOut]:
    """Return all links with their total click counts, newest first."""
    rows = db.execute(
        select(Link, func.count(Click.id))
        .outerjoin(Click, Click.link_id == Link.id)
        .group_by(Link.id)
        .order_by(Link.created_at.desc())
    ).all()

    return [
        LinkOut(
            code=link.code,
            original_url=link.original_url,
            created_at=link.created_at,
            clicks=count,
        )
        for link, count in rows
    ]


@app.get("/api/links/{code}/stats", response_model=StatsResponse)
def link_stats(code: str, db: Session = Depends(get_db)) -> StatsResponse:
    """Return click statistics and a daily time-series for one link."""
    link = db.scalar(select(Link).where(Link.code == code))
    if link is None:
        raise HTTPException(status_code=404, detail="Link not found")

    # Bucket clicks by calendar day (UTC) for the time-series chart.
    day = func.strftime("%Y-%m-%d", Click.created_at)
    rows = db.execute(
        select(day, func.count(Click.id))
        .where(Click.link_id == link.id)
        .group_by(day)
        .order_by(day)
    ).all()

    series = [TimeSeriesPoint(date=date, clicks=count) for date, count in rows]
    total = sum(point.clicks for point in series)

    return StatsResponse(
        code=link.code,
        original_url=link.original_url,
        total_clicks=total,
        series=series,
    )


@app.get("/{code}")
def redirect(code: str, request: Request, db: Session = Depends(get_db)) -> RedirectResponse:
    """Redirect a short code to its original URL and record the click."""
    link = db.scalar(select(Link).where(Link.code == code))
    if link is None:
        raise HTTPException(status_code=404, detail="Short link not found")

    click = Click(
        link_id=link.id,
        referrer=request.headers.get("referer"),
        user_agent=request.headers.get("user-agent"),
    )
    db.add(click)
    db.commit()

    return RedirectResponse(url=link.original_url, status_code=302)
