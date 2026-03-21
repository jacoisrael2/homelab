import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.daily_plan import DailyPlan, PlanVisit
from app.schemas.daily_plan import (
    DailyPlanCreate, DailyPlanUpdate, DailyPlanRead,
    PlanVisitCreate, PlanVisitUpdate, PlanVisitRead,
    ReorderItem,
)

router = APIRouter(tags=["daily-plans"])


# ── Daily Plans ──────────────────────────────────────────────────────────────

@router.get("/destinations/{dest_id}/daily-plans", response_model=list[DailyPlanRead])
async def list_daily_plans(dest_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(DailyPlan)
        .where(DailyPlan.destination_id == dest_id)
        .options(selectinload(DailyPlan.visits))
        .order_by(DailyPlan.plan_date)
    )
    return list(result.scalars().all())


@router.post("/destinations/{dest_id}/daily-plans", response_model=DailyPlanRead, status_code=201)
async def create_daily_plan(dest_id: str, body: DailyPlanCreate, db: AsyncSession = Depends(get_db)):
    # Resolve trip_id from destination
    from app.models.destination import Destination
    dest_result = await db.execute(select(Destination).where(Destination.id == dest_id))
    dest = dest_result.scalar_one_or_none()
    if not dest:
        raise HTTPException(status_code=404, detail="Destination not found")

    plan = DailyPlan(
        id=str(uuid.uuid4()),
        destination_id=dest_id,
        trip_id=dest.trip_id,
        **body.model_dump(),
    )
    db.add(plan)
    await db.flush()
    result = await db.execute(
        select(DailyPlan)
        .where(DailyPlan.id == plan.id)
        .options(selectinload(DailyPlan.visits))
    )
    return result.scalar_one()


@router.get("/daily-plans/{plan_id}", response_model=DailyPlanRead)
async def get_daily_plan(plan_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(DailyPlan)
        .where(DailyPlan.id == plan_id)
        .options(selectinload(DailyPlan.visits))
    )
    plan = result.scalar_one_or_none()
    if not plan:
        raise HTTPException(status_code=404, detail="Daily plan not found")
    return plan


@router.put("/daily-plans/{plan_id}", response_model=DailyPlanRead)
async def update_daily_plan(plan_id: str, body: DailyPlanUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(DailyPlan).where(DailyPlan.id == plan_id))
    plan = result.scalar_one_or_none()
    if not plan:
        raise HTTPException(status_code=404, detail="Daily plan not found")

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(plan, field, value)

    await db.flush()
    result = await db.execute(
        select(DailyPlan)
        .where(DailyPlan.id == plan.id)
        .options(selectinload(DailyPlan.visits))
    )
    return result.scalar_one()


@router.delete("/daily-plans/{plan_id}", status_code=204)
async def delete_daily_plan(plan_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(DailyPlan).where(DailyPlan.id == plan_id))
    plan = result.scalar_one_or_none()
    if not plan:
        raise HTTPException(status_code=404, detail="Daily plan not found")
    await db.delete(plan)


# ── Visits ───────────────────────────────────────────────────────────────────

@router.post("/daily-plans/{plan_id}/visits", response_model=PlanVisitRead, status_code=201)
async def add_visit(plan_id: str, body: PlanVisitCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(DailyPlan).where(DailyPlan.id == plan_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Daily plan not found")

    visit = PlanVisit(id=str(uuid.uuid4()), daily_plan_id=plan_id, **body.model_dump())
    db.add(visit)
    await db.flush()
    return visit


@router.put("/visits/{visit_id}", response_model=PlanVisitRead)
async def update_visit(visit_id: str, body: PlanVisitUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(PlanVisit).where(PlanVisit.id == visit_id))
    visit = result.scalar_one_or_none()
    if not visit:
        raise HTTPException(status_code=404, detail="Visit not found")

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(visit, field, value)

    await db.flush()
    return visit


@router.delete("/visits/{visit_id}", status_code=204)
async def delete_visit(visit_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(PlanVisit).where(PlanVisit.id == visit_id))
    visit = result.scalar_one_or_none()
    if not visit:
        raise HTTPException(status_code=404, detail="Visit not found")
    await db.delete(visit)


@router.post("/daily-plans/{plan_id}/reorder", status_code=204)
async def reorder_visits(plan_id: str, body: list[ReorderItem], db: AsyncSession = Depends(get_db)):
    for item in body:
        result = await db.execute(
            select(PlanVisit)
            .where(PlanVisit.id == item.visit_id, PlanVisit.daily_plan_id == plan_id)
        )
        visit = result.scalar_one_or_none()
        if visit:
            visit.visit_order = item.new_order
    await db.flush()
