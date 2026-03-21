import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.activity import Activity
from app.schemas.activity import ActivityCreate, ActivityUpdate, ActivityRead

router = APIRouter(tags=["activities"])


@router.get("/destinations/{dest_id}/activities", response_model=list[ActivityRead])
async def list_activities(dest_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Activity)
        .where(Activity.destination_id == dest_id)
        .order_by(Activity.activity_date, Activity.activity_time)
    )
    return list(result.scalars().all())


@router.post("/destinations/{dest_id}/activities", response_model=ActivityRead, status_code=201)
async def create_activity(
    dest_id: str, body: ActivityCreate, db: AsyncSession = Depends(get_db)
):
    activity = Activity(id=str(uuid.uuid4()), destination_id=dest_id, **body.model_dump())
    db.add(activity)
    await db.flush()
    await db.refresh(activity)
    return activity


@router.put("/activities/{activity_id}", response_model=ActivityRead)
async def update_activity(
    activity_id: str, body: ActivityUpdate, db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Activity).where(Activity.id == activity_id))
    activity = result.scalar_one_or_none()
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(activity, field, value)

    await db.flush()
    await db.refresh(activity)
    return activity


@router.delete("/activities/{activity_id}", status_code=204)
async def delete_activity(activity_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Activity).where(Activity.id == activity_id))
    activity = result.scalar_one_or_none()
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    await db.delete(activity)
