from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

from app.config import BASE_DIR, settings
from app.services.data_service import categories, load_knowledge
from app.services.retriever_service import search_knowledge


router = APIRouter(tags=["knowledge"])
templates = Jinja2Templates(directory=str(BASE_DIR / "app" / "templates"))


@router.get("/knowledge")
def page(request: Request):
    return templates.TemplateResponse("knowledge.html", {"request": request, "settings": settings, "categories": categories()})


@router.get("/api/knowledge/search")
def search(q: str = "", category: str = "", limit: int = 10):
    if q:
        rows = search_knowledge(q, category or None, limit)
    else:
        rows = [row for row in load_knowledge() if not category or row.get("category") == category][:limit]
    return {"items": rows, "total": len(rows)}
