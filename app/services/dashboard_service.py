from collections import Counter

from app.services.campus_service import read_missed_questions
from app.services.data_service import categories, load_knowledge
from app.services.log_service import read_chat_logs, read_feedback_logs
from app.services.student_service import list_tasks


def dashboard_metrics() -> dict:
    logs = read_chat_logs(limit=500)
    feedback = read_feedback_logs(limit=500)
    missed = read_missed_questions(limit=500)
    tasks = list_tasks()
    knowledge = load_knowledge()
    source_counter = Counter()
    question_counter = Counter()
    for item in logs:
        answer = item.get("answer", "")
        question = item.get("question", "")
        question_counter[question] += 1
        if "星火" in answer:
            source_counter["spark"] += 1
        elif item.get("sources"):
            source_counter["knowledge"] += 1
        else:
            source_counter["local"] += 1
    helpful = sum(1 for item in feedback if item.get("rating") == "helpful")
    satisfaction = round(helpful / len(feedback) * 100, 1) if feedback else 100.0
    hit_rate = round((1 - len(missed) / max(len(logs), 1)) * 100, 1)
    return {
        "chat_total": len(logs),
        "knowledge_total": len(knowledge),
        "category_total": len(categories()),
        "missed_total": len(missed),
        "hit_rate": max(0, hit_rate),
        "satisfaction": satisfaction,
        "task_total": len(tasks),
        "task_done": sum(1 for item in tasks if item.get("status") == "done"),
        "source_counter": dict(source_counter),
        "top_questions": question_counter.most_common(6),
        "category_distribution": Counter(row.get("category", "未分类") for row in knowledge).most_common(),
        "recent_missed": missed[-6:],
        "recent_logs": logs[-6:],
    }
