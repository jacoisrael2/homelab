import json
import os
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import httpx

from app.database.session import get_db
from app.models.trip import Trip
from app.models.destination import Destination
from app.models.food_suggestion import FoodSuggestion
from app.schemas.food_suggestion import FoodSuggestionRequest, FoodSuggestionOut, FoodDish

router = APIRouter(tags=["food"])

CACHE_HOURS = 24


async def _call_openai(prompt: str) -> str:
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
                "max_tokens": 2048,
                "messages": [
                    {
                        "role": "system",
                        "content": "Você é um especialista em gastronomia local. Responda APENAS com JSON válido, sem markdown, sem explicações.",
                    },
                    {"role": "user", "content": prompt},
                ],
            },
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]


@router.post("/trips/{trip_id}/food-suggestions", response_model=FoodSuggestionOut)
async def get_food_suggestions(
    trip_id: str,
    body: FoodSuggestionRequest,
    db: AsyncSession = Depends(get_db),
):
    trip_result = await db.execute(select(Trip).where(Trip.id == trip_id))
    trip = trip_result.scalar_one_or_none()
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")

    dest_result = await db.execute(
        select(Destination).where(Destination.id == body.destination_id)
    )
    destination = dest_result.scalar_one_or_none()
    if not destination:
        raise HTTPException(status_code=404, detail="Destination not found")

    # Check cache (24h)
    cache_result = await db.execute(
        select(FoodSuggestion).where(
            FoodSuggestion.trip_id == trip_id,
            FoodSuggestion.destination_id == body.destination_id,
        )
    )
    cached = cache_result.scalar_one_or_none()

    if cached and not body.force_refresh:
        age = datetime.utcnow() - cached.created_at.replace(tzinfo=None)
        if age < timedelta(hours=CACHE_HOURS):
            dishes = [FoodDish(**d) for d in json.loads(cached.suggestions_json)]
            return FoodSuggestionOut(
                id=cached.id,
                trip_id=trip_id,
                destination_id=body.destination_id,
                city=cached.city,
                dishes=dishes,
                created_at=cached.created_at,
                cached=True,
            )

    # Build dietary restrictions string
    try:
        restrictions_list = json.loads(trip.dietary_restrictions or "[]")
    except Exception:
        restrictions_list = []
    restrictions_str = ", ".join(restrictions_list) if restrictions_list else "nenhuma restrição especificada"

    prompt = f"""Para a cidade {destination.city}, {destination.country}, sugira 8 pratos típicos e tradicionais que um turista deve experimentar.

RESTRIÇÕES ALIMENTARES OBRIGATÓRIAS: {restrictions_str}

Retorne APENAS este JSON válido:
{{
  "dishes": [
    {{
      "name": "Nome do prato em português",
      "local_name": "Nome original na língua local",
      "description": "Descrição em 1-2 frases",
      "where_to_find": "Onde encontrar (tipo de restaurante, mercado, etc.)",
      "price_range_eur": "Faixa de preço em EUR (ex: €5-€15)",
      "spicy_level": 0,
      "is_safe": true,
      "warning": null
    }}
  ]
}}

Regras:
- spicy_level: inteiro de 0 (sem picante) a 5 (muito picante)
- is_safe: false se contiver ingrediente proibido pelas restrições alimentares
- warning: string explicando o problema se is_safe for false, null caso contrário
- Retorne APENAS o JSON, sem markdown, sem explicações"""

    raw = await _call_openai(prompt)

    try:
        data = json.loads(raw.strip())
        dishes_raw = data.get("dishes", data) if isinstance(data, dict) else data
        dishes = [FoodDish(**d) for d in dishes_raw]
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Failed to parse AI response: {str(e)}")

    dishes_json = json.dumps([d.model_dump() for d in dishes], ensure_ascii=False)

    if cached:
        cached.suggestions_json = dishes_json
        cached.city = destination.city
        cached.created_at = datetime.utcnow()
        await db.flush()
        await db.refresh(cached)
        suggestion_id = cached.id
        created_at = cached.created_at
    else:
        new_suggestion = FoodSuggestion(
            trip_id=trip_id,
            destination_id=body.destination_id,
            city=destination.city,
            suggestions_json=dishes_json,
        )
        db.add(new_suggestion)
        await db.flush()
        await db.refresh(new_suggestion)
        suggestion_id = new_suggestion.id
        created_at = new_suggestion.created_at

    return FoodSuggestionOut(
        id=suggestion_id,
        trip_id=trip_id,
        destination_id=body.destination_id,
        city=destination.city,
        dishes=dishes,
        created_at=created_at,
        cached=False,
    )


@router.get("/trips/{trip_id}/food-suggestions", response_model=list[FoodSuggestionOut])
async def list_food_suggestions(trip_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(FoodSuggestion).where(FoodSuggestion.trip_id == trip_id)
    )
    out = []
    for s in result.scalars().all():
        try:
            dishes = [FoodDish(**d) for d in json.loads(s.suggestions_json)]
        except Exception:
            dishes = []
        out.append(FoodSuggestionOut(
            id=s.id,
            trip_id=trip_id,
            destination_id=s.destination_id,
            city=s.city,
            dishes=dishes,
            created_at=s.created_at,
            cached=True,
        ))
    return out
