"""
AI Routes
=========
GPT-4o-powered features:
- POST /ai/optimize-day/{daily_plan_id}   - Route optimizer
- POST /ai/spiritual-guide/{dest_id}       - Spiritual guide per city
- POST /ai/chat/{trip_id}                  - General trip assistant chat
"""

import os
import json
import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.daily_plan import DailyPlan, PlanVisit
from app.models.destination import Destination
from app.models.trip import Trip
from app.models.reservation import Reservation

router = APIRouter(prefix="/ai", tags=["ai"])


async def call_openai(system: str, user: str, max_tokens: int = 1500) -> str:
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key or api_key == "PLACEHOLDER":
        raise HTTPException(
            status_code=503,
            detail="AI service not configured — add OPENAI_API_KEY secret",
        )
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(
            "https://api.openai.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": "gpt-4o",
                "max_tokens": max_tokens,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
            },
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]


# ── Route Optimizer ──────────────────────────────────────────────────────────

class OptimizeResponse(BaseModel):
    hotel_departure_time: str = ""
    optimized_order: list[dict]
    total_route_distance: str = ""
    total_walking_time: str
    warnings: list[str]
    spiritual_intention: str
    summary: str


@router.post("/optimize-day/{plan_id}", response_model=OptimizeResponse)
async def optimize_day(plan_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(DailyPlan)
        .where(DailyPlan.id == plan_id)
        .options(selectinload(DailyPlan.visits))
    )
    plan = result.scalar_one_or_none()
    if not plan:
        raise HTTPException(status_code=404, detail="Daily plan not found")

    dest_result = await db.execute(
        select(Destination).where(Destination.id == plan.destination_id)
    )
    dest = dest_result.scalar_one_or_none()

    # Find next destination (for travel day context)
    next_dest = None
    if plan.is_travel_day and dest:
        next_result = await db.execute(
            select(Destination)
            .where(
                Destination.trip_id == plan.trip_id,
                Destination.sort_order > dest.sort_order,
            )
            .order_by(Destination.sort_order)
            .limit(1)
        )
        next_dest = next_result.scalar_one_or_none()

    reservation_ids = [v.reservation_id for v in plan.visits if v.reservation_id]
    reservations: dict[str, Reservation] = {}
    if reservation_ids:
        res_result = await db.execute(
            select(Reservation).where(Reservation.id.in_(reservation_ids))
        )
        for r in res_result.scalars().all():
            reservations[r.id] = r

    visits_text = ""
    for i, v in enumerate(sorted(plan.visits, key=lambda x: x.visit_order)):
        r = reservations.get(v.reservation_id or "")
        fixed_time = f" [FIXED at {r.time}]" if r and r.time else ""
        hours = ""
        if v.opening_time or v.closing_time:
            hours = f" (open {v.opening_time or '?'}–{v.closing_time or '?'})"
        ticket = (
            f" [ticket {v.ticket_currency} {v.ticket_price}]"
            if v.ticket_required and v.ticket_price
            else (" [ticket required]" if v.ticket_required else "")
        )
        dur = f" ~{v.estimated_duration_minutes}min" if v.estimated_duration_minutes else ""
        visits_text += f"  {i+1}. [id:{v.id}] [{v.category or 'other'}] {v.name}{hours}{dur}{ticket}{fixed_time}\n"
        if v.address:
            visits_text += f"     Address: {v.address}\n"

    city = dest.city if dest else "unknown city"
    country = dest.country if dest else ""
    hotel = (dest.accommodation_name or "hotel") if dest else "hotel"
    hotel_address = (dest.accommodation_address or "") if dest else ""
    checkin_time = (dest.accommodation_checkin_time or "") if dest else ""
    checkout_time = (dest.accommodation_checkout_time or "") if dest else ""

    # Day-type context block
    day_context = ""
    if plan.day_number == 1 and checkin_time:
        day_context = f"\n⚠️ FIRST DAY — check-in at {checkin_time}. First visits start AFTER check-in.\n"
    if plan.is_travel_day:
        if checkout_time:
            day_context += f"\n⚠️ TRAVEL DAY — check-out at {checkout_time}. All visits must finish BEFORE check-out.\n"
        else:
            day_context += "\n⚠️ TRAVEL DAY — finish all visits before early afternoon to allow check-out and travel.\n"
        if plan.transport_note:
            day_context += f"Transport: {plan.transport_note}\n"
        if next_dest:
            day_context += f"Next destination: {next_dest.city}, {next_dest.country}\n"
        day_context += "Route ends at transport station, NOT back at hotel.\n"

    system_prompt = (
        f"You are a travel route optimizer for a Catholic pilgrimage couple visiting {city}, {country}. "
        "Return ONLY valid JSON with no markdown fences or explanation."
    )

    user_prompt = f"""Starting point: {hotel}
Hotel address: {hotel_address or '(unknown)'}
Date: {plan.plan_date} — Day {plan.day_number or '?'} in {city}, {country}{day_context}

Visits planned:
{visits_text if visits_text else '  (no visits yet)'}

PRIORITY RULES:
1. Catholic churches and basilicas → FIRST (morning Mass 07:00-09:00 if possible)
2. Museums and monuments → midday (book timed entries if ticket required)
3. Restaurants → lunch break around 13:00
4. Tourist attractions and viewpoints → afternoon
5. Travel day: ALL visits done before check-out time

ROUTING RULES:
- ALL routes start from the hotel address above
- Group visits by geographic proximity / neighborhood
- Minimize backtracking — cluster by area
- Walking: ~15 min/km; prefer routes under 20 min on foot
- Use public transport (bus/metro/tram) for distances over 1.5 km
- Respect opening hours strictly — flag any impossible timing
- Fixed reservation times are immovable
- End near hotel (unless travel day: end at transport station)

Return ONLY valid JSON matching this exact schema:
{{
  "hotel_departure_time": "HH:MM",
  "optimized_order": [
    {{
      "visit_id": "exact UUID from the [id:...] tags above",
      "name": "visit name",
      "suggested_arrival": "HH:MM",
      "suggested_departure": "HH:MM",
      "travel_from_previous": "e.g. '15 min walk' or '30 min tram'",
      "travel_mode": "walking | bus | metro | tram | taxi",
      "neighborhood": "district or area name",
      "notes": "optional practical tip"
    }}
  ],
  "total_route_distance": "e.g. '8.5 km'",
  "total_walking_time": "e.g. '1h 45min'",
  "warnings": ["string — only if a visit has impossible timing or constraint"],
  "spiritual_intention": "one sentence spiritual intention for the day",
  "summary": "2-3 sentences overview of the day"
}}"""

    raw = await call_openai(system_prompt, user_prompt, max_tokens=2000)

    text = raw.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    text = text.strip()

    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        raise HTTPException(status_code=502, detail=f"AI returned invalid JSON: {text[:300]}")

    return OptimizeResponse(**parsed)


# ── Spiritual Guide ──────────────────────────────────────────────────────────

class SpiritualGuideResponse(BaseModel):
    content: str
    cached: bool


@router.post("/spiritual-guide/{dest_id}", response_model=SpiritualGuideResponse)
async def spiritual_guide(
    dest_id: str,
    force_refresh: bool = False,
    db: AsyncSession = Depends(get_db),
):
    dest_result = await db.execute(select(Destination).where(Destination.id == dest_id))
    dest = dest_result.scalar_one_or_none()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")

    if dest.spiritual_guide and not force_refresh:
        return SpiritualGuideResponse(content=dest.spiritual_guide, cached=True)

    plans_result = await db.execute(
        select(DailyPlan)
        .where(DailyPlan.destination_id == dest_id)
        .options(selectinload(DailyPlan.visits))
    )
    plans = plans_result.scalars().all()

    spiritual_visits = [
        v.name
        for p in plans
        for v in p.visits
        if v.category in ("church", "museum", "monument")
    ]

    stay_days = 0
    try:
        from datetime import date
        stay_days = (
            date.fromisoformat(str(dest.departure_date))
            - date.fromisoformat(str(dest.arrival_date))
        ).days
    except Exception:
        pass

    sites_text = (
        "\n".join(f"  - {s}" for s in spiritual_visits)
        if spiritual_visits
        else "  (no spiritual sites planned yet)"
    )

    system_prompt = (
        "You are a knowledgeable Catholic spiritual director and travel guide. "
        "Provide warm, faith-filled, practical guidance for Catholic pilgrims."
    )

    user_prompt = f"""Provide a spiritual guide for a Catholic pilgrimage couple spending {stay_days} days in {dest.city}, {dest.country}.

Spiritual sites they will visit:
{sites_text}

Please provide a warm, faith-filled response with these sections (use these exact headings):

**City Spiritual Significance**
2-3 sentences about the city's Catholic/Christian heritage and importance.

**Patron Saint or Spiritual Theme**
The main saint, shrine, or spiritual theme associated with this city.

**Daily Spiritual Intentions**
One intention per day (Day 1, Day 2, etc.) connected to the sites they will visit.

**Suggested Prayer or Devotion**
A prayer, chaplet, or devotion particularly suited to this city or its patron.

**Practical Spiritual Tip**
One practical tip for deepening the spiritual experience (e.g. arrival time for Mass, specific chapel, etc.)

**Scripture or Blessing**
A fitting Scripture verse or blessing for their time in {dest.city}."""

    content = await call_openai(system_prompt, user_prompt, max_tokens=1200)

    dest.spiritual_guide = content
    await db.flush()

    return SpiritualGuideResponse(content=content, cached=False)


# ── Trip Chat ────────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str


@router.post("/chat/{trip_id}", response_model=ChatResponse)
async def trip_chat(trip_id: str, body: ChatRequest, db: AsyncSession = Depends(get_db)):
    trip_result = await db.execute(select(Trip).where(Trip.id == trip_id))
    trip = trip_result.scalar_one_or_none()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    dests_result = await db.execute(
        select(Destination)
        .where(Destination.trip_id == trip_id)
        .order_by(Destination.sort_order)
    )
    dests = dests_result.scalars().all()
    dest_text = "\n".join(
        f"  - {d.city}, {d.country} ({d.arrival_date} → {d.departure_date})"
        for d in dests
    )

    system_prompt = (
        f'You are a helpful Catholic pilgrimage travel assistant for a couple on their trip "{trip.name}". '
        f"Trip dates: {trip.start_date} to {trip.end_date}. "
        f"Budget: {trip.base_currency_code} {trip.total_budget:,.2f}. "
        f"Destinations:\n{dest_text if dest_text else '(none yet)'}\n\n"
        "The couple is Catholic and values spiritual experiences — churches, Mass, pilgrimage sites. "
        "Answer helpfully and concisely. Include Mass times or spiritual tips where relevant."
    )

    reply = await call_openai(system_prompt, body.message, max_tokens=800)
    return ChatResponse(reply=reply)
