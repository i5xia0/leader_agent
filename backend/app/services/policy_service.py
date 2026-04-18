from app.schemas.agent import ReplyPolicy


def choose_policy(intent: str) -> ReplyPolicy:
    mapping = {
        "logistics": ReplyPolicy(
            policy_name="logistics_reassure",
            tone="calm",
            rules=[
                "不要编造物流进度",
                "优先安抚用户情绪",
            ],
        ),
        "refund": ReplyPolicy(
            policy_name="refund_safe",
            tone="careful",
            rules=[
                "不要直接承诺退款成功",
                "建议引导到售后流程",
            ],
        ),
        "complaint": ReplyPolicy(
            policy_name="complaint_escalate",
            tone="empathetic",
            rules=[
                "先表达歉意",
                "必要时建议人工介入",
            ],
            escalation_message="如您方便，也可以转接人工客服继续为您处理。",
        ),
    }

    return mapping.get(
        intent,
        ReplyPolicy(
            policy_name="general_reply",
            tone="helpful",
            rules=["保持礼貌、清晰、不过度承诺"],
        ),
    )
