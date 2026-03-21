import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.reservation import Reservation
from app.schemas.reservation import ReservationCreate, ReservationUpdate, ReservationRead

router = APIRouter(tags=["reservations"])


@router.get("/trips/{trip_id}/reservations", response_model=list[ReservationRead])
async def list_reservations(trip_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Reservation)
        .where(Reservation.trip_id == trip_id)
        .order_by(Reservation.date, Reservation.time)
    )
    return list(result.scalars().all())


@router.post("/trips/{trip_id}/reservations", response_model=ReservationRead, status_code=201)
async def create_reservation(
    trip_id: str, body: ReservationCreate, db: AsyncSession = Depends(get_db)
):
    # Duplicate check: same name + same date within the same trip
    existing = await db.execute(
        select(Reservation).where(
            Reservation.trip_id == trip_id,
            Reservation.name == body.name,
            Reservation.date == body.date,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=409,
            detail=f"A reservation for '{body.name}' on {body.date} already exists in this trip.",
        )

    reservation = Reservation(
        id=str(uuid.uuid4()),
        trip_id=trip_id,
        **body.model_dump(),
    )
    db.add(reservation)
    await db.flush()
    await db.refresh(reservation)
    return reservation


@router.get("/reservations/{reservation_id}", response_model=ReservationRead)
async def get_reservation(reservation_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Reservation).where(Reservation.id == reservation_id)
    )
    reservation = result.scalar_one_or_none()
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    return reservation


@router.put("/reservations/{reservation_id}", response_model=ReservationRead)
async def update_reservation(
    reservation_id: str, body: ReservationUpdate, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Reservation).where(Reservation.id == reservation_id)
    )
    reservation = result.scalar_one_or_none()
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")

    updates = body.model_dump(exclude_unset=True)

    # Duplicate check if name or date is changing
    new_name = updates.get("name", reservation.name)
    new_date = updates.get("date", reservation.date)
    if "name" in updates or "date" in updates:
        dup = await db.execute(
            select(Reservation).where(
                Reservation.trip_id == reservation.trip_id,
                Reservation.name == new_name,
                Reservation.date == new_date,
                Reservation.id != reservation_id,
            )
        )
        if dup.scalar_one_or_none():
            raise HTTPException(
                status_code=409,
                detail=f"A reservation for '{new_name}' on {new_date} already exists in this trip.",
            )

    for field, value in updates.items():
        setattr(reservation, field, value)

    await db.flush()
    await db.refresh(reservation)
    return reservation


@router.delete("/reservations/{reservation_id}", status_code=204)
async def delete_reservation(reservation_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Reservation).where(Reservation.id == reservation_id)
    )
    reservation = result.scalar_one_or_none()
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    await db.delete(reservation)
