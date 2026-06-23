from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

from app.config import BASE_DIR, settings
from app.services.evaluation_service import run_evaluation


router = APIRouter(tags=["evaluation"])
templates = Jinja2Templates(directory=str(BASE_DIR / "app" / "templates"))


@router.get("/evaluation")
def page(request: Request):
    return templates.TemplateResponse("evaluation.html", {"request": request, "settings": settings})


@router.post("/api/evaluation/run")
def run():
    return run_evaluation()
