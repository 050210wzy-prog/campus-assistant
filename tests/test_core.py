from app.services.evaluation_service import run_evaluation
from app.services.rag_service import answer_question
from app.services.tool_service import calculate_gpa


def test_rag_leave_answer():
    response = answer_question("我发烧了想请三天病假怎么办", "test")
    assert "病假" in response["answer"]
    assert response["sources"]


def test_gpa_tool():
    result = calculate_gpa("85,90,78")
    assert "3.00" in result["result"]


def test_evaluation_passes():
    report = run_evaluation()
    assert report["accuracy"] >= 75
