import json
from datetime import datetime

from app.config import BASE_DIR


PROFILE_FILE = BASE_DIR / "data" / "student_profile.json"
TASK_FILE = BASE_DIR / "data" / "tasks.json"


DEFAULT_PROFILE = {
    "name": "",
    "grade": "",
    "college": "",
    "major": "",
    "dorm": "",
    "gpa": "",
    "failed_courses": 0,
    "difficulty_certified": False,
    "interests": "",
    "updated_at": "",
}


FLOW_LIBRARY = {
    "leave": {
        "title": "请假办理",
        "category": "学生事务",
        "steps": ["确认请假类型与天数", "准备证明材料", "提交线上/书面申请", "等待辅导员或学院审批", "返校后及时销假"],
    },
    "repair": {
        "title": "宿舍报修",
        "category": "后勤服务",
        "steps": ["记录楼栋寝室和故障物品", "拍照或描述故障", "提交后勤报修", "等待维修人员联系", "确认维修完成"],
    },
    "course": {
        "title": "选课退课",
        "category": "教务事务",
        "steps": ["查看教务系统公告", "确认退课/补选期限", "登录教务系统操作", "截图保存结果", "特殊情况联系学院和教务处"],
    },
    "scholarship": {
        "title": "奖助评定",
        "category": "资助评优",
        "steps": ["核对绩点和挂科情况", "准备成绩与证明材料", "提交申请表", "参加班级评议", "关注学院公示"],
    },
    "card": {
        "title": "一卡通补办",
        "category": "校园服务",
        "steps": ["立即挂失校园卡", "准备学生证或身份证", "到一卡通服务中心补办", "确认余额和原卡失效"],
    },
}


def _read_json(path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def get_profile() -> dict:
    profile = dict(DEFAULT_PROFILE)
    profile.update(_read_json(PROFILE_FILE, {}))
    return profile


def save_profile(payload: dict) -> dict:
    profile = dict(DEFAULT_PROFILE)
    profile.update(payload)
    profile["updated_at"] = datetime.now().isoformat(timespec="seconds")
    _write_json(PROFILE_FILE, profile)
    return profile


def profile_summary() -> str:
    profile = get_profile()
    parts = []
    if profile.get("grade") or profile.get("college"):
        parts.append(f"{profile.get('grade', '')}{profile.get('college', '')}".strip())
    if profile.get("major"):
        parts.append(profile["major"])
    if profile.get("dorm"):
        parts.append(f"宿舍 {profile['dorm']}")
    if profile.get("gpa"):
        parts.append(f"绩点 {profile['gpa']}")
    if profile.get("difficulty_certified"):
        parts.append("已完成困难认定")
    return "；".join(parts)


def list_tasks() -> list[dict]:
    rows = _read_json(TASK_FILE, [])
    return sorted(rows, key=lambda item: (item.get("status") == "done", item.get("created_at", "")), reverse=False)


def add_task(payload: dict) -> dict:
    rows = _read_json(TASK_FILE, [])
    next_id = max([int(item.get("id", 0)) for item in rows] or [0]) + 1
    item = {
        "id": next_id,
        "title": payload.get("title", "校园事务"),
        "category": payload.get("category", "校园事务"),
        "due": payload.get("due", ""),
        "source_question": payload.get("source_question", ""),
        "steps": [step for step in payload.get("steps", []) if step],
        "status": "todo",
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    rows.append(item)
    _write_json(TASK_FILE, rows)
    return item


def update_task_status(task_id: int, status: str) -> dict:
    rows = _read_json(TASK_FILE, [])
    for item in rows:
        if int(item.get("id", 0)) == task_id:
            item["status"] = status
            item["updated_at"] = datetime.now().isoformat(timespec="seconds")
            _write_json(TASK_FILE, rows)
            return item
    raise ValueError("任务不存在")


def delete_task(task_id: int) -> None:
    rows = _read_json(TASK_FILE, [])
    rows = [item for item in rows if int(item.get("id", 0)) != task_id]
    _write_json(TASK_FILE, rows)


def flow_for_key(key: str) -> dict:
    return FLOW_LIBRARY.get(key, FLOW_LIBRARY["leave"])
