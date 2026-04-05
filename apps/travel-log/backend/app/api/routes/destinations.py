import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.destination import Destination
from app.schemas.destination import DestinationCreate, DestinationUpdate, DestinationRead
from app.services.geocoding import geocode_city, enrich_with_map_links

router = APIRouter(tags=["destinations"])


def _with_links(dest: Destination) -> DestinationRead:
    """Convert ORM object to DestinationRead, injecting computed map links."""
    data = {c.name: getattr(dest, c.name) for c in Destination.__table__.columns}
    data["activities"] = dest.activities if hasattr(dest, "activities") else []
    data.update(enrich_with_map_links(dest))
    return DestinationRead(**data)


@router.get("/trips/{trip_id}/destinations", response_model=list[DestinationRead])
async def list_destinations(trip_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Destination)
        .where(Destination.trip_id == trip_id)
        .options(selectinload(Destination.activities))
        .order_by(Destination.sort_order, Destination.arrival_date)
    )
    return [_with_links(d) for d in result.scalars().all()]


@router.post("/trips/{trip_id}/destinations", response_model=DestinationRead, status_code=201)
async def create_destination(
    trip_id: str, body: DestinationCreate, db: AsyncSession = Depends(get_db)
):
    dest = Destination(id=str(uuid.uuid4()), trip_id=trip_id, **body.model_dump())
    # Auto-geocode if no coordinates provided
    if not dest.latitude or not dest.longitude:
        lat, lng = await geocode_city(dest.city, dest.country)
        dest.latitude = lat
        dest.longitude = lng
    db.add(dest)
    await db.flush()
    result = await db.execute(
        select(Destination)
        .where(Destination.id == dest.id)
        .options(selectinload(Destination.activities))
    )
    return _with_links(result.scalar_one())


@router.get("/destinations/{dest_id}", response_model=DestinationRead)
async def get_destination(dest_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Destination)
        .where(Destination.id == dest_id)
        .options(selectinload(Destination.activities))
    )
    dest = result.scalar_one_or_none()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")
    return _with_links(dest)


@router.put("/destinations/{dest_id}", response_model=DestinationRead)
async def update_destination(
    dest_id: str, body: DestinationUpdate, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Destination).where(Destination.id == dest_id))
    dest = result.scalar_one_or_none()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(dest, field, value)

    await db.flush()
    result = await db.execute(
        select(Destination)
        .where(Destination.id == dest.id)
        .options(selectinload(Destination.activities))
    )
    return _with_links(result.scalar_one())


@router.delete("/destinations/{dest_id}", status_code=204)
async def delete_destination(dest_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Destination).where(Destination.id == dest_id))
    dest = result.scalar_one_or_none()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")
    await db.delete(dest)


@router.post("/destinations/{dest_id}/geocode", response_model=DestinationRead)
async def geocode_destination(dest_id: str, db: AsyncSession = Depends(get_db)):
    """Fetch and save coordinates for an existing destination."""
    result = await db.execute(
        select(Destination)
        .where(Destination.id == dest_id)
        .options(selectinload(Destination.activities))
    )
    dest = result.scalar_one_or_none()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")
    lat, lng = await geocode_city(dest.city, dest.country)
    if lat is None:
        raise HTTPException(status_code=422, detail=f"Could not geocode {dest.city}, {dest.country}")
    dest.latitude = lat
    dest.longitude = lng
    await db.flush()
    return _with_links(dest)


@router.post("/destinations/geocode-all", response_model=dict)
async def geocode_all_destinations(
    trip_id: str = Query(...), db: AsyncSession = Depends(get_db)
):
    """Geocode all destinations in a trip that are missing coordinates."""
    result = await db.execute(
        select(Destination).where(Destination.trip_id == trip_id)
    )
    destinations = result.scalars().all()
    updated = 0
    for dest in destinations:
        if not dest.latitude or not dest.longitude:
            lat, lng = await geocode_city(dest.city, dest.country)
            if lat is not None:
                dest.latitude = lat
                dest.longitude = lng
                updated += 1
    await db.flush()
    return {"updated": updated, "total": len(destinations)}
