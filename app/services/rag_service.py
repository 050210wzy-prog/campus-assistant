from app.config import settings
from app.services.campus_service import record_missed_question
from app.services.log_service import write_chat_log
from app.services.memory_service import add_message, get_history
from app.services.retriever_service import search_knowledge
from app.services.risk_service import detect_risk
from app.services.student_service import profile_summary
from app.services.tool_service import detect_tool


SYSTEM_RULES = """你是校园生活百事通助手。只能依据给定校园规则回答。
如果规则没有相关信息，应明确说明不确定，并建议咨询辅导员或相关部门。
回答要简洁、友好、可执行，并列出下一步建议。"""

GENERAL_RULES = """你是 CampusMate 校园生活百事通助手。
当前问题没有命中本地校园规则，请作为通用智能助手回答。
回答要自然、简洁、友好；如果问题涉及具体学校政策、实时信息或高风险事项，请提醒用户以学校官方通知或相关部门答复为准。"""

MIN_RAG_SCORE = 1.2
RAG_INTENT_KEYWORDS = [
    "请假",
    "病假",
    "事假",
    "公假",
    "奖学金",
    "助学金",
    "困难认定",
    "宿舍",
    "寝室",
    "报修",
    "一卡通",
    "校园卡",
    "选课",
    "选错",
    "退课",
    "退选",
    "补选",
    "教务",
    "教务系统",
    "课程",
    "成绩",
    "绩点",
    "gpa",
    "考试",
    "补考",
    "图书馆",
    "校园网",
    "心理咨询",
    "社团",
    "实习",
    "学生证",
    "休学",
    "复学",
    "学籍",
    "毕业",
    "处分",
    "晚归",
    "门禁",
]
GENERAL_INTENT_KEYWORDS = ["介绍", "概况", "简介", "是什么学校", "学校怎么样", "历史", "官网", "地址", "专业有哪些"]


def _provider_label() -> str:
    provider = settings.llm_provider.lower().strip()
    if provider == "spark":
        return f"讯飞星火 X2（{settings.spark_model}）"
    if provider == "deepseek":
        return f"DeepSeek（{settings.deepseek_model}）"
    return provider or "未配置"


def _is_model_identity_question(question: str) -> bool:
    lowered = question.lower()
    keywords = ["什么模型", "哪个模型", "接入什么", "接入了什么", "底层模型", "model", "api", "大模型"]
    return any(keyword in lowered for keyword in keywords)


def _should_use_general_llm(question: str) -> bool:
    lowered = question.lower()
    if any(keyword in lowered for keyword in GENERAL_INTENT_KEYWORDS):
        return True
    return not any(keyword in lowered for keyword in RAG_INTENT_KEYWORDS)


def _model_identity_answer() -> str:
    provider = settings.llm_provider.lower().strip()
    configured = bool(settings.spark_api_password if provider == "spark" else settings.deepseek_api_key)
    status = "已配置并优先调用" if configured else "未配置密钥，当前使用本地 RAG 降级"
    return (
        f"当前系统接入的是：{_provider_label()}。\n\n"
        f"调用状态：{status}。\n"
        "工作方式：校园规则命中时使用本地知识库进行 RAG 回答；校园规则没有可靠命中时，调用已接入的大模型进行通用回答。"
    )


def _offline_answer(question: str, docs: list[dict], tool_result: dict | None = None) -> str:
    if tool_result:
        return f"{tool_result['result']}\n\n说明：{tool_result.get('detail', '')}".strip()
    if not docs:
        return "我在当前知识库中没有检索到足够相关的校园规则。建议你联系辅导员、教学秘书或对应业务部门确认最新要求。"
    top = docs[0]
    next_step = "下一步建议：准备相关材料，并按来源规定联系辅导员或对应部门办理。"
    return f"{top['answer']}\n\n{next_step}"


def _append_evidence_summary(answer: str, docs: list[dict]) -> str:
    if not docs:
        return answer
    top = docs[0]
    if top.get("answer", "") in answer:
        return answer
    return f"{answer}\n\n依据摘要：{top['answer']}\n来源：{top.get('source', '校园知识库')}"


def _append_profile_hint(answer: str, question: str) -> str:
    summary = profile_summary()
    if not summary:
        return answer
    keywords = ["奖学金", "助学金", "困难", "请假", "宿舍", "报修", "选课", "退课", "补考", "成绩", "绩点"]
    if not any(keyword in question for keyword in keywords):
        return answer
    return f"{answer}\n\n个性化提醒：已结合你的校园画像（{summary}）给出建议；具体政策仍以学校最新通知为准。"


def _llm_answer(question: str, docs: list[dict], history: list[dict]) -> str | None:
    provider = settings.llm_provider.lower().strip()
    api_key = settings.spark_api_password if provider == "spark" else settings.deepseek_api_key
    if not api_key:
        return None
    try:
        from openai import OpenAI

        base_url = settings.spark_base_url if provider == "spark" else settings.deepseek_base_url
        model = settings.spark_model if provider == "spark" else settings.deepseek_model
        client = OpenAI(api_key=api_key, base_url=base_url)
        context = "\n".join(
            f"[{idx + 1}] 分类：{doc['category']}；问题：{doc['question']}；答案：{doc['answer']}；来源：{doc['source']}"
            for idx, doc in enumerate(docs)
        )
        recent = "\n".join(f"{item['role']}: {item['content']}" for item in history[-6:])
        prompt = f"{SYSTEM_RULES}\n\n【最近对话】\n{recent}\n\n【校园规则】\n{context}\n\n【学生问题】\n{question}\n\n【回答】"
        kwargs = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.2,
            "user": "campusmate-user",
        }
        if provider == "spark":
            kwargs["extra_body"] = {"thinking": {"type": settings.spark_thinking}}
        response = client.chat.completions.create(**kwargs)
        return response.choices[0].message.content
    except Exception:
        return None


def _general_llm_answer(question: str, history: list[dict]) -> str | None:
    provider = settings.llm_provider.lower().strip()
    api_key = settings.spark_api_password if provider == "spark" else settings.deepseek_api_key
    if not api_key:
        return None
    try:
        from openai import OpenAI

        base_url = settings.spark_base_url if provider == "spark" else settings.deepseek_base_url
        model = settings.spark_model if provider == "spark" else settings.deepseek_model
        client = OpenAI(api_key=api_key, base_url=base_url)
        recent = "\n".join(f"{item['role']}: {item['content']}" for item in history[-6:])
        prompt = f"{GENERAL_RULES}\n\n【最近对话】\n{recent}\n\n【用户问题】\n{question}\n\n【回答】"
        kwargs = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.4,
            "user": "campusmate-user",
        }
        if provider == "spark":
            kwargs["extra_body"] = {"thinking": {"type": settings.spark_thinking}}
        response = client.chat.completions.create(**kwargs)
        return response.choices[0].message.content
    except Exception:
        return None


def _has_reliable_docs(docs: list[dict]) -> bool:
    return bool(docs) and float(docs[0].get("score", 0)) >= MIN_RAG_SCORE


def answer_question(question: str, session_id: str = "default") -> dict:
    add_message(session_id, "user", question)
    history = get_history(session_id)
    if _is_model_identity_question(question):
        answer = _model_identity_answer()
        add_message(session_id, "assistant", answer)
        payload = {
            "answer": answer,
            "sources": [],
            "tool": None,
            "confidence": 100,
            "answer_source": "model_info",
            "model": _provider_label(),
            "history": get_history(session_id),
        }
        write_chat_log({"session_id": session_id, "question": question, "answer": answer, "sources": []})
        return payload

    tool_result = detect_tool(question)
    risk = detect_risk(question)
    docs = search_knowledge(question, limit=4)
    prefer_general_llm = _should_use_general_llm(question)
    has_reliable_docs = _has_reliable_docs(docs) and not prefer_general_llm
    answer = None
    answer_source = "local_fallback"
    if not tool_result:
        if has_reliable_docs:
            answer = _llm_answer(question, docs, history)
            answer_source = "rag_llm" if answer else "rag_local"
            if answer:
                answer = _append_evidence_summary(answer, docs)
        else:
            answer = _general_llm_answer(question, history)
            answer_source = "general_llm" if answer else "local_fallback"
            record_missed_question(question, session_id)
    if not answer:
        answer = _offline_answer(question, docs if has_reliable_docs else [], tool_result)
        if tool_result:
            answer_source = "tool"
    answer = _append_profile_hint(answer, question)
    add_message(session_id, "assistant", answer)
    confidence = 0
    if tool_result:
        confidence = 95
    elif has_reliable_docs:
        confidence = min(95, int(float(docs[0]["score"]) * 18 + 45))
    elif answer:
        confidence = 60
    payload = {
        "answer": answer,
        "sources": docs if has_reliable_docs else [],
        "tool": tool_result,
        "confidence": confidence,
        "answer_source": answer_source,
        "model": _provider_label() if answer_source in {"rag_llm", "general_llm", "model_info"} else "本地规则引擎",
        "risk": risk,
        "history": get_history(session_id),
    }
    write_chat_log(
        {
            "session_id": session_id,
            "question": question,
            "answer": answer,
            "sources": [doc.get("source") for doc in docs] if has_reliable_docs else [],
        }
    )
    return payload
