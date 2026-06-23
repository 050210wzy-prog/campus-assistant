from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

from app.config import BASE_DIR, settings
from app.services.campus_service import (
    add_lost_found,
    generate_document_template,
    list_contacts,
    list_lost_found,
    list_notices,
)


router = APIRouter(tags=["campus"])
templates = Jinja2Templates(directory=str(BASE_DIR / "app" / "templates"))


@router.get("/campus")
def page(request: Request):
    return templates.TemplateResponse(
        "campus.html",
        {
            "request": request,
            "settings": settings,
            "notices": list_notices(),
            "lost_found": list_lost_found(),
            "contacts": list_contacts(),
        },
    )


@router.get("/api/campus/notices")
def notices(category: str = ""):
    return {"items": list_notices(category)}


@router.get("/api/campus/lost-found")
def lost_found(keyword: str = ""):
    return {"items": list_lost_found(keyword)}


@router.post("/api/campus/lost-found")
def create_lost_found(payload: dict):
    return {"ok": True, "item": add_lost_found(payload)}


@router.get("/api/campus/contacts")
def contacts(keyword: str = ""):
    return {"items": list_contacts(keyword)}


@router.post("/api/campus/template/{kind}")
def template(kind: str, payload: dict):
    return generate_document_template(kind, payload)
