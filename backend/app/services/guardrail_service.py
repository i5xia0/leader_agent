FORBIDDEN_PHRASES = [
    "保证赔偿",
    "已经退款成功",
    "已经为您退款成功",
]


def validate_reply(reply: str) -> str:
    for phrase in FORBIDDEN_PHRASES:
        if phrase in reply:
            return "您好，这边会先为您核实具体情况，再尽快协助您处理。"

    return reply
