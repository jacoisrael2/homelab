from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.destination import Destination
from app.models.travel_note import TravelNote
from app.schemas.travel_note import TravelNoteCreate, TravelNoteRead, TravelNoteUpdate

router = APIRouter(tags=["notes"])


async def _to_read(note: TravelNote, db: AsyncSession) -> TravelNoteRead:
    city = None
    if note.destination_id:
        dest = await db.get(Destination, note.destination_id)
        city = dest.city if dest else None
    data = {c.name: getattr(note, c.name) for c in TravelNote.__table__.columns}
    data["destination_city"] = city
    return TravelNoteRead(**data)


@router.get("/notes", response_model=list[TravelNoteRead])
async def list_notes(
    trip_id: str,
    destination_id: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    is_done: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    q = select(TravelNote).where(TravelNote.trip_id == trip_id)
    if destination_id is not None:
        q = q.where(TravelNote.destination_id == destination_id)
    if category:
        q = q.where(TravelNote.category == category)
    if is_done is not None:
        q = q.where(TravelNote.is_done == is_done)
    q = q.order_by(TravelNote.order_index, TravelNote.created_at.desc())
    notes = (await db.execute(q)).scalars().all()
    return [await _to_read(n, db) for n in notes]


@router.post("/notes", response_model=TravelNoteRead, status_code=201)
async def create_note(body: TravelNoteCreate, db: AsyncSession = Depends(get_db)):
    note = TravelNote(**body.model_dump())
    db.add(note)
    await db.flush()
    await db.refresh(note)
    return await _to_read(note, db)


@router.get("/notes/{nid}", response_model=TravelNoteRead)
async def get_note(nid: int, db: AsyncSession = Depends(get_db)):
    note = await db.get(TravelNote, nid)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    return await _to_read(note, db)


@router.put("/notes/{nid}", response_model=TravelNoteRead)
async def update_note(nid: int, body: TravelNoteUpdate, db: AsyncSession = Depends(get_db)):
    note = await db.get(TravelNote, nid)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(note, k, v)
    await db.flush()
    await db.refresh(note)
    return await _to_read(note, db)


@router.patch("/notes/{nid}/toggle", response_model=TravelNoteRead)
async def toggle_done(nid: int, db: AsyncSession = Depends(get_db)):
    note = await db.get(TravelNote, nid)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    note.is_done = not note.is_done
    await db.flush()
    await db.refresh(note)
    return await _to_read(note, db)


@router.delete("/notes/{nid}", status_code=204)
async def delete_note(nid: int, db: AsyncSession = Depends(get_db)):
    note = await db.get(TravelNote, nid)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    await db.delete(note)
