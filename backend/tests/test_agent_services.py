from app.services.classifier_service import classify_message
from app.services.guardrail_service import validate_reply
from app.services.policy_service import choose_policy
from app.services.reply_service import generate_reply


def test_classify_message_detects_logistics() -> None:
    result = classify_message("快递怎么还没到？")

    assert result.intent == "logistics"
    assert result.needs_human is False


def test_classify_message_detects_complaint_and_human_handoff() -> None:
    result = classify_message("商品坏了，而且客服一直不回")

    assert result.intent == "complaint"
    assert result.needs_human is True


def test_choose_policy_returns_refund_policy() -> None:
    policy = choose_policy("refund")

    assert policy.policy_name == "refund_safe"
    assert "不要直接承诺退款成功" in policy.rules


def test_validate_reply_rewrites_forbidden_promise() -> None:
    reply = validate_reply("我们保证赔偿并且已经退款成功。")

    assert "核实具体情况" in reply


def test_generate_reply_uses_logistics_template_in_stub_mode() -> None:
    policy = choose_policy("logistics")

    reply = generate_reply(
        user_input="快递怎么还没到？",
        policy=policy,
        history=[],
        provider="stub",
    )

    assert "物流" in reply or "配送" in reply
