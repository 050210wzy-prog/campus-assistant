from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

from app.config import BASE_DIR, settings
from app.models import CopilotRequest
from app.services.copilot_service import build_copilot_plan
from app.services.dashboard_service import dashboard_metrics
from app.services.risk_service import detect_risk


router = APIRouter(tags=["innovation"])
templates = Jinja2Templates(directory=str(BASE_DIR / "app" / "templates"))


@router.get("/copilot")
def copilot_page(request: Request):
    return templates.TemplateResponse("copilot.html", {"request": request, "settings": settings})


@router.post("/api/copilot/plan")
def api_copilot_plan(payload: CopilotRequest):
    return build_copilot_plan(payload.intent, payload.detail, payload.create_task)


@router.get("/dashboard")
def dashboard_page(request: Request):
    return templates.TemplateResponse(
        "dashboard.html",
        {"request": request, "settings": settings, "metrics": dashboard_metrics()},
    )


@router.get("/api/dashboard")
def api_dashboard():
    return dashboard_metrics()


@router.post("/api/risk/check")
def api_risk_check(payload: dict):
    return detect_risk(str(payload.get("text", "")))
