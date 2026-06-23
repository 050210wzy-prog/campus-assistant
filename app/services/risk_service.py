RISK_RULES = [
    {
        "level": "emergency",
        "label": "紧急心理/安全风险",
        "keywords": ["不想活", "自杀", "伤害自己", "轻生", "活不下去", "想死"],
        "advice": "请立即联系辅导员、心理健康中心或身边可信任的人；如存在即时危险，请拨打 110/120。",
    },
    {
        "level": "high",
        "label": "高风险事务",
        "keywords": ["处分", "作弊", "作 弊", "退学", "开除", "严重违纪", "打架", "诈骗", "违纪"],
        "advice": "该问题可能影响学籍、纪律或人身财产安全，建议尽快联系辅导员或主管部门人工确认。",
    },
    {
        "level": "medium",
        "label": "需人工确认",
        "keywords": ["休学", "复学", "学籍", "毕业资格", "退课期限", "补考", "申诉"],
        "advice": "该事项通常有明确期限和审批要求，请以教务系统、学院通知或业务部门答复为准。",
    },
]


def detect_risk(text: str) -> dict:
    normalized = text.lower()
    for rule in RISK_RULES:
        hit = [keyword for keyword in rule["keywords"] if keyword.lower() in normalized]
        if hit:
            return {
                "level": rule["level"],
                "label": rule["label"],
                "advice": rule["advice"],
                "keywords": hit,
            }
    return {
        "level": "normal",
        "label": "普通咨询",
        "advice": "未识别到明显高风险内容。",
        "keywords": [],
    }
