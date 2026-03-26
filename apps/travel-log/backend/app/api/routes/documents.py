import io
import urllib.parse
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.models.travel_document import TravelDocument
from app.schemas.travel_document import TravelDocumentMeta, TravelDocumentUpdate

router = APIRouter(prefix="/documents", tags=["documents"])

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20MB

ALLOWED_TYPES = {
    "image/jpeg", "image/jpg", "image/png", "image/webp", "image/gif",
    "image/heic", "application/pdf",
}


def _make_thumbnail(file_data: bytes, file_type: str) -> Optional[bytes]:
    """Generate a thumbnail for images. Returns None if not possible."""
    try:
        from PIL import Image
        if "image" not in file_type:
            return None
        img = Image.open(io.BytesIO(file_data))
        img.thumbnail((200, 200))
        # Convert to RGB if needed (e.g., RGBA PNG)
        if img.mode not in ("RGB", "L"):
            img = img.convert("RGB")
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=80)
        return buf.getvalue()
    except Exception:
        return None


def _doc_to_meta(doc: TravelDocument) -> TravelDocumentMeta:
    return TravelDocumentMeta(
        id=doc.id,
        trip_id=doc.trip_id,
        name=doc.name,
        category=doc.category,
        file_name=doc.file_name,
        file_type=doc.file_type,
        file_size=doc.file_size,
        notes=doc.notes,
        is_sensitive=doc.is_sensitive,
        created_at=doc.created_at,
        has_thumbnail=doc.thumbnail_data is not None,
    )


@router.post("/upload", response_model=TravelDocumentMeta, status_code=201)
async def upload_document(
    trip_id: str = Form(...),
    name: str = Form(...),
    category: str = Form("other"),
    notes: Optional[str] = Form(None),
    is_sensitive: bool = Form(True),
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail=f"Tipo de arquivo não suportado: {file.content_type}")

    file_data = await file.read()
    if len(file_data) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="Arquivo muito grande. Máximo: 20MB")

    thumbnail = _make_thumbnail(file_data, file.content_type or "")

    doc = TravelDocument(
        trip_id=trip_id,
        name=name,
        category=category,
        file_name=file.filename or "document",
        file_type=file.content_type or "application/octet-stream",
        file_size=len(file_data),
        file_data=file_data,
        thumbnail_data=thumbnail,
        notes=notes,
        is_sensitive=is_sensitive,
    )
    db.add(doc)
    await db.flush()
    await db.refresh(doc)
    return _doc_to_meta(doc)


@router.get("", response_model=list[TravelDocumentMeta])
async def list_documents(
    trip_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(TravelDocument)
        .where(TravelDocument.trip_id == trip_id)
        .order_by(TravelDocument.created_at.desc())
    )
    return [_doc_to_meta(d) for d in result.scalars().all()]


@router.get("/{doc_id}", response_model=TravelDocumentMeta)
async def get_document(doc_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(TravelDocument).where(TravelDocument.id == doc_id))
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Documento não encontrado")
    return _doc_to_meta(doc)


@router.get("/{doc_id}/view")
async def view_document(doc_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(TravelDocument).where(TravelDocument.id == doc_id))
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Documento não encontrado")
    encoded_name = urllib.parse.quote(doc.file_name, safe='')
    return Response(
        content=bytes(doc.file_data) if isinstance(doc.file_data, memoryview) else doc.file_data,
        media_type=doc.file_type,
        headers={"Content-Disposition": f"inline; filename*=UTF-8''{encoded_name}"},
    )


@router.get("/{doc_id}/download")
async def download_document(doc_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(TravelDocument).where(TravelDocument.id == doc_id))
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Documento não encontrado")
    encoded_name = urllib.parse.quote(doc.file_name, safe='')
    return Response(
        content=bytes(doc.file_data) if isinstance(doc.file_data, memoryview) else doc.file_data,
        media_type=doc.file_type,
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{encoded_name}"},
    )


@router.get("/{doc_id}/thumbnail")
async def get_thumbnail(doc_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(TravelDocument).where(TravelDocument.id == doc_id))
    doc = result.scalar_one_or_none()
    if not doc or not doc.thumbnail_data:
        raise HTTPException(status_code=404, detail="Thumbnail não disponível")
    return Response(content=doc.thumbnail_data, media_type="image/jpeg")


@router.put("/{doc_id}", response_model=TravelDocumentMeta)
async def update_document(
    doc_id: int,
    body: TravelDocumentUpdate,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(TravelDocument).where(TravelDocument.id == doc_id))
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Documento não encontrado")
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(doc, field, value)
    await db.flush()
    await db.refresh(doc)
    return _doc_to_meta(doc)


@router.delete("/{doc_id}", status_code=204)
async def delete_document(doc_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(TravelDocument).where(TravelDocument.id == doc_id))
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Documento não encontrado")
    await db.delete(doc)
