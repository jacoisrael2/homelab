import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.destination import Destination
from app.schemas.destination import DestinationCreate, DestinationUpdate, DestinationRead

router = APIRouter(tags=["destinations"])


@router.get("/trips/{trip_id}/destinations", response_model=list[DestinationRead])
async def list_destinations(trip_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Destination)
        .where(Destination.trip_id == trip_id)
        .options(selectinload(Destination.activities))
        .order_by(Destination.sort_order, Destination.arrival_date)
    )
    return list(result.scalars().all())


@router.post("/trips/{trip_id}/destinations", response_model=DestinationRead, status_code=201)
async def create_destination(
    trip_id: str, body: DestinationCreate, db: AsyncSession = Depends(get_db)
):
    dest = Destination(id=str(uuid.uuid4()), trip_id=trip_id, **body.model_dump())
    db.add(dest)
    await db.flush()
    await db.expire(dest)
    result = await db.execute(
        select(Destination)
        .where(Destination.id == dest.id)
        .options(selectinload(Destination.activities))
    )
    return result.scalar_one()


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
    return dest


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
    await db.expire(dest)
    result = await db.execute(
        select(Destination)
        .where(Destination.id == dest.id)
        .options(selectinload(Destination.activities))
    )
    return result.scalar_one()


@router.delete("/destinations/{dest_id}", status_code=204)
async def delete_destination(dest_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Destination).where(Destination.id == dest_id))
    dest = result.scalar_one_or_none()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")
    await db.delete(dest)
