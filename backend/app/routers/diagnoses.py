"""FR-02..FR-07, FR-11: upload, analysis, history, single record, deletion."""

import uuid
from typing import Annotated

from fastapi import APIRouter, File, Query, Request, Response, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import select

from ..deps import CatalogueDep, DbDep, LangDep, SettingsDep, UserDep
from ..errors import ApiError
from ..images import check_declared_type
from ..models import DiagnosisRecord
from ..rate_limit import client_key
from ..schemas import DiagnosisOut, Error
from ..services import create_diagnosis, get_owned, to_out

router = APIRouter(prefix="/diagnoses", tags=["diagnoses"])

_ERR = {401: {"model": Error}, 404: {"model": Error}}


async def _read_limited(upload: UploadFile, limit: int) -> bytes:
    chunks, total = [], 0
    while chunk := await upload.read(1024 * 1024):
        total += len(chunk)
        if total > limit:
            raise ApiError(413, "payload_too_large", f"Image exceeds the {limit:,} byte limit")
        chunks.append(chunk)
    return b"".join(chunks)


@router.post("", status_code=status.HTTP_201_CREATED, response_model=DiagnosisOut,
             responses={401: {"model": Error}, 413: {"model": Error}, 415: {"model": Error},
                        422: {"model": Error}, 429: {"model": Error}, 503: {"model": Error}})
async def create(
    request: Request, user: UserDep, db: DbDep, settings: SettingsDep,
    catalogue: CatalogueDep, lang: LangDep, image: Annotated[UploadFile, File()],
) -> DiagnosisOut:
    request.app.state.limiter.check(client_key(request, "upload"),
                                    settings.rate_limit_upload, settings.rate_limit_window_seconds)
    declared = request.headers.get("content-length")
    if declared and declared.isdigit() and int(declared) > settings.max_upload_bytes + 64_000:
        limit = settings.max_upload_bytes
        raise ApiError(413, "payload_too_large", f"Image exceeds the {limit:,} byte limit")
    check_declared_type(image.content_type)
    data = await _read_limited(image, settings.max_upload_bytes)
    from starlette.concurrency import run_in_threadpool  # CPU-bound inference off the event loop

    record = await run_in_threadpool(
        create_diagnosis, db, user, data, request.app.state.engine,
        request.app.state.storage, catalogue, settings.max_image_side,
    )
    return to_out(record, catalogue, lang)


@router.get("", response_model=list[DiagnosisOut], responses={401: {"model": Error}})
def history(
    user: UserDep, db: DbDep, catalogue: CatalogueDep, lang: LangDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[DiagnosisOut]:
    rows = db.scalars(
        select(DiagnosisRecord)
        .where(DiagnosisRecord.user_id == user.id, DiagnosisRecord.deleted_at.is_(None))
        .order_by(DiagnosisRecord.created_at.desc())
        .limit(limit).offset(offset)
    ).unique().all()
    return [to_out(r, catalogue, lang) for r in rows]


@router.get("/{id}", response_model=DiagnosisOut, responses=_ERR)
def detail(id: uuid.UUID, user: UserDep, db: DbDep, catalogue: CatalogueDep, lang: LangDep) -> DiagnosisOut:
    return to_out(get_owned(db, user, id), catalogue, lang)


@router.get("/{id}/image", response_class=FileResponse, responses=_ERR,
            summary="Download the stored (metadata-free) image of an owned record")
def image(id: uuid.UUID, user: UserDep, db: DbDep, request: Request) -> FileResponse:
    record = get_owned(db, user, id)
    path = request.app.state.storage.path(record.image_path)
    if not path.exists():
        raise ApiError(404, "not_found", "Image not found")
    return FileResponse(path, media_type="image/jpeg", headers={"Cache-Control": "private, no-store"})


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT, responses=_ERR)
def delete(id: uuid.UUID, user: UserDep, db: DbDep, request: Request) -> Response:
    record = get_owned(db, user, id)
    name = record.image_path
    db.delete(record)
    db.commit()
    request.app.state.storage.delete(name)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
