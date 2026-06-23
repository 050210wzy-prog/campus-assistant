import json
from datetime import datetime

from app.config import BASE_DIR


NOTICE_FILE = BASE_DIR / "data" / "notices.json"
LOST_FOUND_FILE = BASE_DIR / "data" / "lost_found.json"
MISSED_FILE = BASE_DIR / "logs" / "missed_questions.jsonl"

CONTACTS = [
    {"name": "辅导员办公室", "scene": "请假、奖助评定、综合测评", "phone": "0551-00000001", "location": "各二级学院办公室"},
    {"name": "教务处", "scene": "选课、成绩、考试、学籍", "phone": "0551-00000002", "location": "行政楼教务窗口"},
    {"name": "后勤报修", "scene": "宿舍水电、门锁、公共设施", "phone": "0551-00000003", "location": "后勤服务大厅"},
    {"name": "一卡通服务中心", "scene": "挂失、补办、余额异常", "phone": "0551-00000004", "location": "校园服务中心一楼"},
    {"name": "心理健康中心", "scene": "心理咨询、危机协助", "phone": "0551-00000005", "location": "大学生活动中心"},
    {"name": "保卫处", "scene": "突发安全、失物招领、校园秩序", "phone": "0551-00000006", "location": "校门值班室"},
]


def _read_json(path):
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")


def list_notices(category: str = "") -> list[dict]:
    rows = _read_json(NOTICE_FILE)
    if category:
        rows = [item for item in rows if item.get("category") == category]
    return sorted(rows, key=lambda item: item.get("date", ""), reverse=True)


def list_lost_found(keyword: str = "") -> list[dict]:
    rows = _read_json(LOST_FOUND_FILE)
    if keyword:
        rows = [
            item
            for item in rows
            if keyword in item.get("title", "") or keyword in item.get("location", "") or keyword in item.get("description", "")
        ]
    return sorted(rows, key=lambda item: item.get("date", ""), reverse=True)


def add_lost_found(payload: dict) -> dict:
    rows = _read_json(LOST_FOUND_FILE)
    next_id = max([int(item.get("id", 0)) for item in rows] or [0]) + 1
    item = {
        "id": next_id,
        "type": payload.get("type", "lost"),
        "title": payload.get("title", "未命名物品"),
        "location": payload.get("location", "未填写地点"),
        "date": payload.get("date") or datetime.now().date().isoformat(),
        "contact": payload.get("contact", "未填写联系方式"),
        "description": payload.get("description", ""),
    }
    rows.append(item)
    _write_json(LOST_FOUND_FILE, rows)
    return item


def list_contacts(keyword: str = "") -> list[dict]:
    if not keyword:
        return CONTACTS
    return [item for item in CONTACTS if keyword in item["name"] or keyword in item["scene"] or keyword in item["location"]]


def generate_document_template(kind: str, payload: dict) -> dict:
    name = payload.get("name", "同学")
    student_id = payload.get("student_id", "学号未填写")
    reason = payload.get("reason", "因个人事务需要办理")
    days = payload.get("days", "")
    if kind == "leave":
        content = f"请假申请\n\n本人{name}（学号：{student_id}），因{reason}，拟申请请假{days}天。请假期间将保持电话畅通，按要求完成课程补学，并在返校后及时销假。\n\n申请人：{name}\n日期：{datetime.now().date().isoformat()}"
        title = "请假申请模板"
    elif kind == "repair":
        content = f"宿舍报修申请\n\n报修人：{name}\n位置：{payload.get('location', '未填写')}\n故障物品：{payload.get('item', '未填写')}\n故障描述：{reason}\n联系电话：{payload.get('phone', '未填写')}\n\n请后勤老师安排维修，谢谢。"
        title = "宿舍报修模板"
    else:
        content = f"事务申请\n\n本人{name}（学号：{student_id}），申请事项：{reason}。\n\n申请人：{name}\n日期：{datetime.now().date().isoformat()}"
        title = "通用申请模板"
    return {"title": title, "content": content}


def record_missed_question(question: str, session_id: str = "default") -> None:
    MISSED_FILE.parent.mkdir(parents=True, exist_ok=True)
    record = {"time": datetime.now().isoformat(timespec="seconds"), "session_id": session_id, "question": question}
    with MISSED_FILE.open("a", encoding="utf-8") as file:
        file.write(json.dumps(record, ensure_ascii=False) + "\n")


def read_missed_questions(limit: int = 50) -> list[dict]:
    if not MISSED_FILE.exists():
        return []
    lines = MISSED_FILE.read_text(encoding="utf-8").splitlines()[-limit:]
    return [json.loads(line) for line in lines if line.strip()]
