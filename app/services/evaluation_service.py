import csv
import json
from datetime import datetime

from app.config import BASE_DIR
from app.services.rag_service import answer_question


TEST_FILE = BASE_DIR / "data" / "test_questions.csv"
REPORT_DIR = BASE_DIR / "reports"
SYNONYMS = {
    "退课": ["退课", "退选", "退改选"],
    "期限": ["期限", "截止时间", "规定时间", "时间段"],
}


def _keyword_hit(keyword: str, answer: str) -> bool:
    candidates = SYNONYMS.get(keyword, [keyword])
    lowered = answer.lower()
    return any(item.lower() in lowered for item in candidates)


def run_evaluation() -> dict:
    results = []
    with TEST_FILE.open("r", encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    for row in rows:
        response = answer_question(row["question"], session_id="evaluation")
        answer = response["answer"]
        keywords = [item for item in row["expected_keywords"].split(";") if item]
        matched = [item for item in keywords if _keyword_hit(item, answer)]
        passed = len(matched) >= max(1, min(2, len(keywords)))
        results.append(
            {
                "question": row["question"],
                "answer": answer,
                "expected_keywords": keywords,
                "matched_keywords": matched,
                "passed": passed,
                "sources": response["sources"],
            }
        )
    total = len(results)
    passed_count = sum(1 for item in results if item["passed"])
    report = {
        "time": datetime.now().isoformat(timespec="seconds"),
        "total": total,
        "passed": passed_count,
        "accuracy": round(passed_count / total * 100, 2) if total else 0,
        "results": results,
    }
    REPORT_DIR.mkdir(exist_ok=True)
    (REPORT_DIR / "evaluation_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report
