from fastapi import APIRouter, HTTPException, Request
from fastapi.templating import Jinja2Templates

from app.config import BASE_DIR, settings
from app.models import ProfileRequest, TaskRequest, TaskStatusRequest
from app.services.student_service import add_task, delete_task, flow_for_key, get_profile, list_tasks, save_profile, update_task_status


router = APIRouter(tags=["student"])
templates = Jinja2Templates(directory=str(BASE_DIR / "app" / "templates"))


@router.get("/student")
def student_page(request: Request):
    return templates.TemplateResponse(
        "student.html",
        {
            "request": request,
            "settings": settings,
            "profile": get_profile(),
            "tasks": list_tasks(),
        },
    )


@router.get("/api/profile")
def api_get_profile():
    return {"profile": get_profile()}


@router.post("/api/profile")
def api_save_profile(payload: ProfileRequest):
    return {"ok": True, "profile": save_profile(payload.model_dump())}


@router.get("/api/tasks")
def api_list_tasks():
    return {"tasks": list_tasks()}


@router.post("/api/tasks")
def api_add_task(payload: TaskRequest):
    return {"ok": True, "task": add_task(payload.model_dump())}


@router.post("/api/tasks/from-flow/{key}")
def api_task_from_flow(key: str):
    flow = flow_for_key(key)
    return {"ok": True, "task": add_task(flow)}


@router.patch("/api/tasks/{task_id}")
def api_update_task(task_id: int, payload: TaskStatusRequest):
    try:
        return {"ok": True, "task": update_task_status(task_id, payload.status)}
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.delete("/api/tasks/{task_id}")
def api_delete_task(task_id: int):
    delete_task(task_id)
    return {"ok": True}
