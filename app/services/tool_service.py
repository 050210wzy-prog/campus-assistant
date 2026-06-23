import re
from datetime import date, datetime

from app.config import settings
from app.services.campus_service import generate_document_template, list_contacts, list_lost_found, list_notices


def get_current_week(target: str | None = None) -> dict:
    start = datetime.strptime(settings.academic_term_start, "%Y-%m-%d").date()
    current = datetime.strptime(target, "%Y-%m-%d").date() if target else date.today()
    days = (current - start).days
    week = max(1, days // 7 + 1)
    return {
        "title": "当前教学周",
        "result": f"现在是第{week}周",
        "detail": f"按校历起始日期 {start.isoformat()} 计算，查询日期为 {current.isoformat()}。",
    }


def calculate_gpa(scores_text: str) -> dict:
    scores = [int(item) for item in re.findall(r"\d+", scores_text)]
    if not scores:
        return {"title": "绩点计算", "result": "请提供成绩，例如：85,90,78。", "detail": ""}
    points = []
    for score in scores:
        if score >= 90:
            points.append(4.0)
        elif score >= 80:
            points.append(3.0)
        elif score >= 70:
            points.append(2.0)
        elif score >= 60:
            points.append(1.0)
        else:
            points.append(0.0)
    gpa = sum(points) / len(points)
    return {
        "title": "绩点计算",
        "result": f"您的平均绩点约为 {gpa:.2f}",
        "detail": f"已识别成绩：{', '.join(map(str, scores))}。本工具使用实训项目内置换算规则。",
    }


def scholarship_check(gpa: float, failed: int = 0, discipline: bool = False) -> dict:
    passed = gpa >= 3.0 and failed == 0 and not discipline
    if passed:
        result = "初步符合综合奖学金基础条件"
        detail = "仍需结合综合素质测评排名、体育测评和学院当年通知。"
    else:
        reasons = []
        if gpa < 3.0:
            reasons.append("平均绩点低于3.0")
        if failed > 0:
            reasons.append("存在挂科记录")
        if discipline:
            reasons.append("存在违纪处分")
        result = "暂不符合综合奖学金基础条件"
        detail = "主要原因：" + "、".join(reasons)
    return {"title": "奖学金资格初筛", "result": result, "detail": detail}


def leave_materials(kind: str, days: int) -> dict:
    materials = ["请假申请表或线上请假记录", "本人联系方式", "请假起止时间和去向说明"]
    if "病" in kind:
        materials.append("校医院或正规医院诊断证明")
    if days > 3:
        materials.append("学院审批意见")
    return {
        "title": "请假材料清单",
        "result": f"{kind or '请假'}建议准备：" + "、".join(materials),
        "detail": "请假后返校当天记得向辅导员销假。",
    }


def repair_template(building: str, room: str, item: str, description: str) -> dict:
    text = f"报修地点：{building}{room}；报修物品：{item}；故障描述：{description}；联系人：请填写姓名和手机号。"
    return {"title": "宿舍报修工单模板", "result": text, "detail": "紧急水电故障建议同时联系宿管值班室。"}


def campus_contacts(keyword: str) -> dict:
    normalized = keyword
    for candidate in ["教务", "后勤", "报修", "心理", "一卡通", "辅导员", "保卫", "宿舍", "学籍", "成绩", "考试"]:
        if candidate in keyword:
            normalized = candidate
            break
    rows = list_contacts(normalized)
    if not rows:
        return {"title": "常用电话", "result": "没有找到相关部门电话。", "detail": "建议联系辅导员进一步确认。"}
    text = "\n".join(f"{item['name']}：{item['phone']}（{item['scene']}，{item['location']}）" for item in rows[:5])
    return {"title": "常用电话", "result": text, "detail": "以上为项目内置演示电话，正式使用请以学校官方公布为准。"}


def campus_notices() -> dict:
    rows = list_notices()
    text = "\n".join(f"{item['date']} [{item['category']}] {item['title']}：{item['content']}" for item in rows[:3])
    return {"title": "校园通知", "result": text, "detail": "更多通知可进入校园服务页面查看。"}


def lost_found_search(keyword: str) -> dict:
    normalized = ""
    for candidate in ["耳机", "校园卡", "一卡通", "卡套", "图书馆", "食堂", "钥匙", "手机", "书包"]:
        if candidate in keyword:
            normalized = candidate
            break
    rows = list_lost_found(normalized)
    if not rows:
        return {"title": "失物招领", "result": "暂无匹配的失物招领信息。", "detail": "可进入校园服务页面发布寻物或招领。"}
    text = "\n".join(f"{'招领' if item['type'] == 'found' else '寻物'}：{item['title']}，地点：{item['location']}，联系：{item['contact']}" for item in rows[:5])
    return {"title": "失物招领", "result": text, "detail": "如涉及贵重物品，建议同时联系保卫处。"}


def detect_tool(question: str) -> dict | None:
    if "第几周" in question or "教学周" in question or "校历" in question:
        return get_current_week()
    if ("绩点" in question or "gpa" in question.lower() or "GPA" in question) and re.search(r"\d", question):
        return calculate_gpa(question)
    if "奖学金" in question and ("符合" in question or "资格" in question):
        scores = [float(item) for item in re.findall(r"\d+(?:\.\d+)?", question)]
        gpa = scores[0] if scores else 0.0
        failed = 1 if "挂科" in question and "无挂科" not in question else 0
        return scholarship_check(gpa=gpa, failed=failed, discipline="处分" in question)
    if "材料" in question and "假" in question:
        days_match = re.search(r"(\d+)\s*天", question)
        days = int(days_match.group(1)) if days_match else 1
        kind = "病假" if "病" in question else "事假"
        return leave_materials(kind, days)
    if "电话" in question or "联系方式" in question or "联系谁" in question:
        return campus_contacts(question)
    if "通知" in question or "公告" in question:
        return campus_notices()
    if ("失物" in question or "招领" in question or "捡到" in question or "丢了" in question) and "一卡通" not in question:
        return lost_found_search(question)
    if "模板" in question or "申请书" in question:
        if "报修" in question:
            template = generate_document_template("repair", {"name": "同学", "reason": "请补充故障描述"})
            return {"title": template["title"], "result": template["content"], "detail": "可进入校园服务中心填写完整信息后生成正式模板。"}
        if "请假" in question or "假" in question:
            template = generate_document_template("leave", {"name": "同学", "reason": "请补充请假事由", "days": "若干"})
            return {"title": template["title"], "result": template["content"], "detail": "可进入校园服务中心填写完整信息后生成正式模板。"}
        template = generate_document_template("general", {"name": "同学", "reason": "请补充申请事项"})
        return {"title": template["title"], "result": template["content"], "detail": "可进入校园服务中心填写完整信息后生成正式模板。"}
    return None


def run_tool(tool: str, payload: dict) -> dict:
    if tool == "week":
        return get_current_week(payload.get("date") or None)
    if tool == "gpa":
        return calculate_gpa(str(payload.get("scores", "")))
    if tool == "scholarship":
        return scholarship_check(float(payload.get("gpa", 0)), int(payload.get("failed", 0)), bool(payload.get("discipline", False)))
    if tool == "leave":
        return leave_materials(str(payload.get("kind", "请假")), int(payload.get("days", 1)))
    if tool == "repair":
        return repair_template(
            str(payload.get("building", "")),
            str(payload.get("room", "")),
            str(payload.get("item", "")),
            str(payload.get("description", "")),
        )
    if tool == "contacts":
        return campus_contacts(str(payload.get("keyword", "")))
    if tool == "notices":
        return campus_notices()
    if tool == "lost_found":
        return lost_found_search(str(payload.get("keyword", "")))
    if tool == "template":
        template = generate_document_template(str(payload.get("kind", "general")), payload)
        return {"title": template["title"], "result": template["content"], "detail": ""}
    return {"title": "工具调用", "result": "未找到对应工具。", "detail": ""}
