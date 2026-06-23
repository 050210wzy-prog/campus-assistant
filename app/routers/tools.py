from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates

from app.config import BASE_DIR, settings
from app.models import ToolRequest
from app.services.tool_service import run_tool


router = APIRouter(tags=["tools"])
templates = Jinja2Templates(directory=str(BASE_DIR / "app" / "templates"))


@router.get("/tools")
def page(request: Request):
    return templates.TemplateResponse("tools.html", {"request": request, "settings": settings})


@router.post("/api/tools/run")
def run(request: ToolRequest):
    return run_tool(request.tool, request.payload)
