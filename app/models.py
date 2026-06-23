from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=500)
    session_id: str = Field(default="default", max_length=80)


class ToolRequest(BaseModel):
    tool: str
    payload: dict = Field(default_factory=dict)


class FeedbackRequest(BaseModel):
    session_id: str = Field(default="default", max_length=80)
    question: str = Field(default="", max_length=500)
    answer: str = Field(default="", max_length=4000)
    rating: str = Field(..., pattern="^(helpful|unhelpful)$")
    reason: str = Field(default="", max_length=500)


class ProfileRequest(BaseModel):
    name: str = Field(default="", max_length=40)
    grade: str = Field(default="", max_length=40)
    college: str = Field(default="", max_length=80)
    major: str = Field(default="", max_length=80)
    dorm: str = Field(default="", max_length=80)
    gpa: str = Field(default="", max_length=20)
    failed_courses: int = Field(default=0, ge=0, le=99)
    difficulty_certified: bool = False
    interests: str = Field(default="", max_length=300)


class TaskRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=120)
    category: str = Field(default="校园事务", max_length=40)
    due: str = Field(default="", max_length=40)
    source_question: str = Field(default="", max_length=500)
    steps: list[str] = Field(default_factory=list)


class TaskStatusRequest(BaseModel):
    status: str = Field(..., pattern="^(todo|doing|done)$")


class KnowledgeCreateRequest(BaseModel):
    category: str = Field(..., min_length=1, max_length=40)
    question: str = Field(..., min_length=1, max_length=300)
    answer: str = Field(..., min_length=1, max_length=2000)
    source: str = Field(default="后台补充知识", max_length=120)
    keywords: str = Field(default="", max_length=300)


class CopilotRequest(BaseModel):
    intent: str = Field(..., min_length=1, max_length=300)
    detail: str = Field(default="", max_length=1000)
    create_task: bool = True
