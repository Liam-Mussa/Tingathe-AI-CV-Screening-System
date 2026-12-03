"""Public vacancy browsing and Director vacancy management."""
from datetime import date
from io import BytesIO
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from api_helpers import (
    DB,
    audit,
    director_only,
    optional_user,
    validate_upload_size,
    vacancy_response,
    _parse_uuid,
)
from config import VACANCY_IMAGE_DIR, MAX_UPLOAD_MB
from models import Category, User, Vacancy, VacancyCriterion
from schemas import VacancyRequest, VacancyResponse
from scoring.criteria import criterion_key

router = APIRouter(prefix="/api/vacancies", tags=["vacancies"])


def _get_vacancy(db: Session, vacancy_id: str) -> Vacancy:
    vacancy = db.get(Vacancy, _parse_uuid(vacancy_id))
    if not vacancy:
        raise HTTPException(status_code=404, detail="Vacancy not found")
    return vacancy
  

def _category(db: Session, name: str) -> Category:
    category = db.query(Category).filter(Category.name == name.strip()).one_or_none()
    if category is None:
        category = Category(name=name.strip())
        db.add(category)
        db.flush()
    return category


def _replace_criteria(vacancy: Vacancy, criteria: list) -> None:
    existing = {criterion_key(item.label): item for item in vacancy.criteria}
    for item in criteria:
        key = criterion_key(item.label)
        if not key:
            continue
        criterion = existing.pop(key, None)
        if criterion is None:
            criterion = VacancyCriterion()
            vacancy.criteria.append(criterion)
        criterion.criterion_type = item.criterion_type
        criterion.label = item.label.strip()
        criterion.required_value = (item.required_value or item.label).strip()
        criterion.weight = item.weight
        criterion.is_mandatory = item.is_mandatory
        criterion.is_applicable = item.is_applicable

    for criterion in existing.values():
        if criterion.scores:
            criterion.is_applicable = False
        else:
            vacancy.criteria.remove(criterion)


def _validate_closing_date(closing_date: date | None, earliest_date: date) -> None:
    if closing_date is not None and closing_date < earliest_date:
        raise HTTPException(
            status_code=422,
            detail="Closing date must be today or a future date.",
        )


@router.post("/images", status_code=status.HTTP_201_CREATED)
async def upload_vacancy_image(
    file: UploadFile = File(...),
    user: User = Depends(director_only),
):
    content = await file.read(MAX_UPLOAD_MB * 1024 * 1024 + 1)
    validate_upload_size(len(content))

    try:
        from PIL import Image, UnidentifiedImageError
    except ImportError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Image processing is unavailable on the server.",
        ) from exc

    try:
        with Image.open(BytesIO(content)) as image:
            if image.format not in {"JPEG", "PNG", "WEBP"}:
                raise HTTPException(
                    status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                    detail="Choose a JPEG, PNG, or WebP image.",
                )
            if image.width * image.height > 25_000_000:
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail="Image dimensions must not exceed 25 megapixels.",
                )
            image.verify()
        with Image.open(BytesIO(content)) as image:
            filename = f"{uuid.uuid4().hex}.jpg"
            image.convert("RGB").save(
                VACANCY_IMAGE_DIR / filename,
                format="JPEG",
                quality=88,
                optimize=True,
            )
    except HTTPException:
        raise
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="The uploaded file is not a readable image.",
        ) from exc

    return {"image_key": filename}


@router.get("/images/{filename}", include_in_schema=False)
def get_vacancy_image(filename: str):
    if not filename.endswith(".jpg") or len(filename) != 36:
        raise HTTPException(status_code=404, detail="Image not found")
    try:
        uuid.UUID(hex=filename[:-4])
    except ValueError:
        raise HTTPException(status_code=404, detail="Image not found") from None

    image_path = VACANCY_IMAGE_DIR / filename
    if not image_path.is_file():
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(image_path, media_type="image/jpeg")


@router.get("", response_model=list[VacancyResponse])
def list_vacancies(
    db: DB,
    user: User | None = Depends(optional_user),
):
    query = db.query(Vacancy).order_by(Vacancy.created_at.desc())
    if not user or user.role != "director":
        query = query.filter(
            Vacancy.status == "open",
            (Vacancy.closing_date.is_(None) | (Vacancy.closing_date >= date.today())),
        )
    return [vacancy_response(vacancy) for vacancy in query.all()]


@router.get("/{vacancy_id}", response_model=VacancyResponse)
def get_vacancy(
    vacancy_id: str,
    db: DB,
    user: User | None = Depends(optional_user),
):
    vacancy = _get_vacancy(db, vacancy_id)
    if vacancy.status != "open" and (not user or user.role != "director"):
        raise HTTPException(status_code=404, detail="Vacancy not found")
    return vacancy_response(vacancy)


@router.post("", response_model=VacancyResponse, status_code=status.HTTP_201_CREATED)
def create_vacancy(
    payload: VacancyRequest,
    db: DB,
    user: User = Depends(director_only),
):
    _validate_closing_date(payload.closing_date, date.today())
    if payload.status == "open" and not payload.criteria:
        raise HTTPException(status_code=400, detail="An open vacancy needs at least one criterion")
    category = _category(db, payload.category)
    vacancy = Vacancy(
        category_id=category.id,
        title=payload.title.strip(),
        summary=payload.summary,
        description=payload.description,
        employment_type=payload.employment_type,
        image_key=payload.image_key,
        status=payload.status,
        closing_date=payload.closing_date,
        created_by=user.id,
    )
    db.add(vacancy)
    db.flush()
    _replace_criteria(vacancy, payload.criteria)
    audit(db, "Created vacancy", user.id, "vacancy", str(vacancy.id), {"title": vacancy.title})
    db.commit()
    db.refresh(vacancy)
    return vacancy_response(vacancy)


@router.put("/{vacancy_id}", response_model=VacancyResponse)
def update_vacancy(
    vacancy_id: str,
    payload: VacancyRequest,
    db: DB,
    user: User = Depends(director_only),
):
    vacancy = _get_vacancy(db, vacancy_id)
    _validate_closing_date(payload.closing_date, date.today())
    category = _category(db, payload.category)
    vacancy.category_id = category.id
    vacancy.title = payload.title.strip()
    vacancy.summary = payload.summary
    vacancy.description = payload.description
    vacancy.employment_type = payload.employment_type
    vacancy.image_key = payload.image_key
    vacancy.status = payload.status
    vacancy.closing_date = payload.closing_date
    _replace_criteria(vacancy, payload.criteria)
    audit(db, "Updated vacancy", user.id, "vacancy", str(vacancy.id), {"title": vacancy.title})
    db.commit()
    db.refresh(vacancy)
    return vacancy_response(vacancy)


@router.post("/{vacancy_id}/publish", response_model=VacancyResponse)
def publish_vacancy(
    vacancy_id: str,
    db: DB,
    user: User = Depends(director_only),
):
    vacancy = _get_vacancy(db, vacancy_id)
    if not vacancy.criteria:
        raise HTTPException(status_code=400, detail="Add at least one screening criterion before publishing")
    vacancy.status = "open"
    audit(db, "Published vacancy", user.id, "vacancy", str(vacancy.id), {"title": vacancy.title})
    db.commit()
    db.refresh(vacancy)
    return vacancy_response(vacancy)


@router.post("/{vacancy_id}/close", response_model=VacancyResponse)
def close_vacancy(
    vacancy_id: str,
    db: DB,
    user: User = Depends(director_only),
):
    vacancy = _get_vacancy(db, vacancy_id)
    if vacancy.status == "closed":
        return vacancy_response(vacancy)
    vacancy.status = "closed"
    audit(db, "Closed vacancy", user.id, "vacancy", str(vacancy.id), {"title": vacancy.title})
    db.commit()
    db.refresh(vacancy)
    return vacancy_response(vacancy)


@router.post("/{vacancy_id}/reopen", response_model=VacancyResponse)
def reopen_vacancy(
    vacancy_id: str,
    db: DB,
    user: User = Depends(director_only),
):
    vacancy = _get_vacancy(db, vacancy_id)
    if not vacancy.criteria:
        raise HTTPException(status_code=400, detail="Add at least one screening criterion before reopening")
    vacancy.status = "open"
    audit(db, "Reopened vacancy", user.id, "vacancy", str(vacancy.id), {"title": vacancy.title})
    db.commit()
    db.refresh(vacancy)
    return vacancy_response(vacancy)


@router.delete("/{vacancy_id}")
def delete_vacancy(vacancy_id: str, db: DB, user: User = Depends(director_only)):
    vacancy = _get_vacancy(db, vacancy_id)
    title = vacancy.title
    audit(db, "Deleted vacancy", user.id, "vacancy", str(vacancy.id), {"title": title})
    db.delete(vacancy)
    db.commit()
    return {"message": "Vacancy deleted successfully"}
