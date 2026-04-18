from app.schemas.agent import ClassificationResult


def classify_message(user_input: str) -> ClassificationResult:
    text = user_input.lower()

    if any(keyword in text for keyword in ("快递", "物流", "配送", "发货")):
        return ClassificationResult(intent="logistics", confidence=0.9, needs_human=False)

    if any(keyword in text for keyword in ("退款", "退货", "退钱", "售后")):
        return ClassificationResult(intent="refund", confidence=0.9, needs_human=False)

    if any(keyword in text for keyword in ("坏了", "破损", "投诉", "不回", "质量")):
        return ClassificationResult(intent="complaint", confidence=0.85, needs_human=True)

    return ClassificationResult(intent="other", confidence=0.6, needs_human=False)
