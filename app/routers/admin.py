import csv
from io import StringIO

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from app.config import BASE_DIR, settings
from app.models import KnowledgeCreateRequest
from app.services.campus_service import read_missed_questions
from app.services.data_service import clear_knowledge_cache, load_knowledge, save_knowledge
from app.services.log_service import read_chat_logs, read_feedback_logs


router = APIRouter(tags=["admin"])
templates = Jinja2Templates(directory=str(BASE_DIR / "app" / "templates"))
ADMIN_COOKIE = "campusmate_admin"


def is_admin(request: Request) -> bool:
    return request.cookies.get(ADMIN_COOKIE) == settings.admin_session_token


def require_admin(request: Request) -> None:
    if not is_admin(request):
        raise HTTPException(status_code=401, detail="请先登录管理后台")


@router.get("/admin/login")
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "settings": settings, "error": ""})


@router.post("/admin/login")
def login(request: Request, username: str = Form(...), password: str = Form(...)):
    if username != settings.admin_username or password != settings.admin_password:
        return templates.TemplateResponse(
            "login.html",
            {"request": request, "settings": settings, "error": "账号或密码不正确"},
            status_code=401,
        )
    response = RedirectResponse(url="/admin", status_code=303)
    response.set_cookie(ADMIN_COOKIE, settings.admin_session_token, httponly=True, samesite="lax")
    return response


@router.post("/admin/logout")
def logout():
    response = RedirectResponse(url="/admin/login", status_code=303)
    response.delete_cookie(ADMIN_COOKIE)
    return response


@router.get("/admin")
def page(request: Request):
    if not is_admin(request):
        return RedirectResponse(url="/admin/login", status_code=303)
    return templates.TemplateResponse(
        "admin.html",
        {
            "request": request,
            "settings": settings,
            "count": len(load_knowledge()),
            "logs": read_chat_logs(),
            "feedback_logs": read_feedback_logs(),
            "missed_questions": read_missed_questions(),
        },
    )


@router.post("/admin/rebuild")
def rebuild(request: Request):
    require_admin(request)
    clear_knowledge_cache()
    return {"ok": True, "message": f"知识库已刷新，共 {len(load_knowledge())} 条。"}


@router.post("/admin/upload")
async def upload(request: Request, file: UploadFile = File(...)):
    require_admin(request)
    content = (await file.read()).decode("utf-8-sig")
    rows = list(csv.DictReader(StringIO(content)))
    save_knowledge(rows)
    return {"ok": True, "message": f"已导入 {len(rows)} 条知识。"}


@router.post("/admin/knowledge")
def create_knowledge(request: Request, payload: KnowledgeCreateRequest):
    require_admin(request)
    rows = load_knowledge()
    next_id = max([int(row.get("id", 0)) for row in rows if str(row.get("id", "")).isdigit()] or [0]) + 1
    rows.append(
        {
            "id": str(next_id),
            "category": payload.category,
            "question": payload.question,
            "answer": payload.answer,
            "source": payload.source or "后台补充知识",
            "keywords": payload.keywords,
        }
    )
    save_knowledge(rows)
    return {"ok": True, "message": f"已加入知识库：{payload.question}", "count": len(rows)}
