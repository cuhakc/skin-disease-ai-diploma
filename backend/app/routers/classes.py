"""FR-09: disease-class catalogue."""

from fastapi import APIRouter
from sqlalchemy import select

from ..deps import CatalogueDep, DbDep, LangDep, UserDep
from ..models import DiseaseClass
from ..schemas import DiseaseClassOut, Error

router = APIRouter(tags=["classes"])


@router.get("/classes", response_model=list[DiseaseClassOut], responses={401: {"model": Error}})
def list_classes(_: UserDep, db: DbDep, catalogue: CatalogueDep, lang: LangDep) -> list[DiseaseClassOut]:
    rows = db.scalars(select(DiseaseClass).order_by(DiseaseClass.id)).all()
    out = []
    for r in rows:
        item = DiseaseClassOut.model_validate(r)
        item.recommendation_text = catalogue.recommendation(r.risk_level, lang)
        out.append(item)
    return out
