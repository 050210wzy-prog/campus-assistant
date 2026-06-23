from app.services.campus_service import generate_document_template, list_contacts
from app.services.retriever_service import search_knowledge
from app.services.risk_service import detect_risk
from app.services.student_service import add_task, get_profile


SCENARIOS = [
    {
        "key": "leave",
        "name": "请假办理",
        "match": ["请假", "病假", "事假", "公假", "销假"],
        "materials": ["请假申请表或线上记录", "请假起止时间", "去向和紧急联系方式", "必要证明材料"],
        "steps": ["确认请假类型和天数", "准备证明材料", "提交申请", "等待审批", "返校销假"],
        "template_kind": "leave",
        "contact_key": "辅导员",
    },
    {
        "key": "scholarship",
        "name": "奖助评定",
        "match": ["奖学金", "助学金", "困难认定", "评优"],
        "materials": ["成绩证明", "综合测评材料", "申请表", "困难认定材料（如适用）"],
        "steps": ["核对基础条件", "准备申请材料", "班级评议", "学院审核", "关注公示"],
        "template_kind": "general",
        "contact_key": "辅导员",
    },
    {
        "key": "course",
        "name": "选课退课",
        "match": ["选课", "退课", "退选", "补选", "课程冲突"],
        "materials": ["教务系统账号", "课程名称和课号", "学院或教务处特殊申请说明（如逾期）"],
        "steps": ["查看教务系统公告", "确认办理期限", "登录教务系统操作", "保存结果截图", "特殊情况联系学院"],
        "template_kind": "general",
        "contact_key": "教务",
    },
    {
        "key": "repair",
        "name": "宿舍报修",
        "match": ["报修", "宿舍", "寝室", "水电", "门锁"],
        "materials": ["楼栋寝室号", "故障物品", "故障照片或描述", "联系电话"],
        "steps": ["记录故障信息", "提交后勤报修", "宿管确认", "等待维修", "确认处理结果"],
        "template_kind": "repair",
        "contact_key": "报修",
    },
    {
        "key": "card",
        "name": "一卡通补办",
        "match": ["一卡通", "校园卡", "挂失", "补办"],
        "materials": ["学生证或身份证", "一卡通账号信息", "挂失记录"],
        "steps": ["立即挂失", "核验身份", "到服务中心补办", "确认余额", "保管新卡"],
        "template_kind": "general",
        "contact_key": "一卡通",
    },
]


def _match_scenario(intent: str) -> dict:
    priority = ["scholarship", "course", "repair", "card", "leave"]
    ordered = sorted(SCENARIOS, key=lambda item: priority.index(item["key"]) if item["key"] in priority else 99)
    for scenario in ordered:
        if any(keyword in intent for keyword in scenario["match"]):
            return scenario
    return next(item for item in SCENARIOS if item["key"] == "course")


def build_copilot_plan(intent: str, detail: str = "", create_task: bool = True) -> dict:
    scenario = _match_scenario(intent + detail)
    profile = get_profile()
    docs = search_knowledge(intent + " " + detail, limit=3)
    contacts = list_contacts(scenario["contact_key"])[:3]
    template = generate_document_template(
        scenario["template_kind"],
        {
            "name": profile.get("name") or "同学",
            "student_id": "请补充学号",
            "reason": detail or intent,
            "days": "请补充",
            "location": profile.get("dorm", ""),
            "item": "请补充",
            "phone": "请补充联系电话",
        },
    )
    risk = detect_risk(intent + detail)
    task = None
    if create_task:
        task = add_task(
            {
                "title": f"{scenario['name']}：{intent}",
                "category": scenario["name"],
                "source_question": intent,
                "steps": scenario["steps"],
            }
        )
    return {
        "scenario": scenario["name"],
        "materials": scenario["materials"],
        "steps": scenario["steps"],
        "template": template,
        "contacts": contacts,
        "knowledge": docs,
        "risk": risk,
        "task": task,
        "profile": profile,
    }
