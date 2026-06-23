from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.config import BASE_DIR, settings
from app.routers import admin, campus, chat, evaluation, innovation, knowledge, student, tools


app = FastAPI(title=settings.app_name)
templates = Jinja2Templates(directory=str(BASE_DIR / "app" / "templates"))

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "app" / "static")), name="static")
app.include_router(chat.router)
app.include_router(knowledge.router)
app.include_router(tools.router)
app.include_router(campus.router)
app.include_router(student.router)
app.include_router(innovation.router)
app.include_router(admin.router)
app.include_router(evaluation.router)


@app.get("/")
def home(request: Request):
    return templates.TemplateResponse("chat.html", {"request": request, "settings": settings})


@app.get("/health")
def health():
    return {"status": "ok", "app": settings.app_name}
