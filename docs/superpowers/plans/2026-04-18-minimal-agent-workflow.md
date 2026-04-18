# Minimal Agent Workflow Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Upgrade the current chat backend into a minimal single-agent workflow that classifies incoming messages, chooses a reply policy, generates a constrained response, and stores the final assistant reply through the existing chat API.

**Architecture:** The existing `messages/stream` endpoint and conversation persistence stay in place. New workflow services handle classification, policy selection, reply generation, and guardrails, while `chat_service` becomes the orchestration layer. Reply generation should prefer provider-backed LLM output when a real provider is configured and fall back to deterministic templates in stub mode or on provider failure.

**Tech Stack:** FastAPI, SQLAlchemy, SQLite, OpenAI-compatible/Ollama providers, pytest

---

## Implementation Notes

- Use `@test-driven-development` for every new workflow behavior.
- Use `@systematic-debugging` if any route, stream, or provider integration behaves unexpectedly.
- Keep the current frontend contract unchanged.
- Avoid schema migrations in this slice unless a blocker appears.

## File Structure

### Create

- `backend/app/schemas/agent.py`
- `backend/app/services/classifier_service.py`
- `backend/app/services/policy_service.py`
- `backend/app/services/reply_service.py`
- `backend/app/services/guardrail_service.py`
- `backend/tests/test_agent_services.py`
- `backend/tests/test_agent_workflow.py`

### Modify

- `backend/app/services/chat_service.py`
- `backend/app/services/__init__.py`
- `backend/app/api/routes/messages.py`
- `backend/tests/test_chat_service.py`
- `README.md`

## Chunk 1: Workflow Building Blocks

### Task 1: Add agent schemas and rule-based classifier

**Files:**
- Create: `backend/app/schemas/agent.py`
- Create: `backend/app/services/classifier_service.py`
- Create: `backend/tests/test_agent_services.py`

- [ ] **Step 1: Write the failing classifier tests**

```python
from app.services.classifier_service import classify_message


def test_classify_message_detects_logistics() -> None:
    result = classify_message("快递怎么还没到？")

    assert result.intent == "logistics"
    assert result.needs_human is False


def test_classify_message_detects_complaint_and_human_handoff() -> None:
    result = classify_message("商品坏了，而且客服一直不回")

    assert result.intent == "complaint"
    assert result.needs_human is True
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `cd backend && source /Users/linked/Documents/leader_agent/.venv/bin/activate && python -m pytest tests/test_agent_services.py -k classify -v`  
Expected: FAIL with missing schema or service imports

- [ ] **Step 3: Implement the minimal classifier**

```python
@dataclass(slots=True)
class ClassificationResult:
    intent: str
    confidence: float
    needs_human: bool
```

```python
def classify_message(user_input: str) -> ClassificationResult:
    text = user_input.lower()
    ...
```

Use deterministic keyword rules for:

- `logistics`
- `refund`
- `complaint`
- `other`

- [ ] **Step 4: Run the tests to verify they pass**

Run: `cd backend && source /Users/linked/Documents/leader_agent/.venv/bin/activate && python -m pytest tests/test_agent_services.py -k classify -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/app/schemas/agent.py backend/app/services/classifier_service.py backend/tests/test_agent_services.py
git commit -m "feat: add rule-based agent classifier"
```

### Task 2: Add policy selection and guardrails

**Files:**
- Create: `backend/app/services/policy_service.py`
- Create: `backend/app/services/guardrail_service.py`
- Modify: `backend/tests/test_agent_services.py`

- [ ] **Step 1: Write the failing policy and guardrail tests**

```python
from app.services.guardrail_service import validate_reply
from app.services.policy_service import choose_policy


def test_choose_policy_returns_refund_policy() -> None:
    policy = choose_policy("refund")

    assert policy.policy_name == "refund_safe"
    assert "不要直接承诺退款成功" in policy.rules


def test_validate_reply_rewrites_forbidden_promise() -> None:
    reply = validate_reply("我们保证赔偿并且已经退款成功。")

    assert "核实具体情况" in reply
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `cd backend && source /Users/linked/Documents/leader_agent/.venv/bin/activate && python -m pytest tests/test_agent_services.py -k 'policy or validate' -v`  
Expected: FAIL with missing policy or guardrail services

- [ ] **Step 3: Implement policy and guardrail services**

```python
@dataclass(slots=True)
class ReplyPolicy:
    policy_name: str
    tone: str
    rules: list[str]
```

Implement:

- `choose_policy(intent: str) -> ReplyPolicy`
- `validate_reply(reply: str) -> str`

Start with hard-coded mappings and forbidden-phrase replacement.

- [ ] **Step 4: Run the tests to verify they pass**

Run: `cd backend && source /Users/linked/Documents/leader_agent/.venv/bin/activate && python -m pytest tests/test_agent_services.py -k 'policy or validate' -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/app/services/policy_service.py backend/app/services/guardrail_service.py backend/tests/test_agent_services.py
git commit -m "feat: add agent policy and guardrails"
```

## Chunk 2: Reply Generation and Orchestration

### Task 3: Add reply generation service

**Files:**
- Create: `backend/app/services/reply_service.py`
- Modify: `backend/tests/test_agent_services.py`

- [ ] **Step 1: Write the failing reply-generation tests**

```python
from app.services.policy_service import choose_policy
from app.services.reply_service import generate_reply


def test_generate_reply_uses_logistics_template_in_stub_mode() -> None:
    policy = choose_policy("logistics")

    reply = generate_reply(
        user_input="快递怎么还没到？",
        policy=policy,
        history=[],
        provider="stub",
    )

    assert "物流" in reply or "配送" in reply
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `cd backend && source /Users/linked/Documents/leader_agent/.venv/bin/activate && python -m pytest tests/test_agent_services.py -k generate_reply -v`  
Expected: FAIL with missing reply service

- [ ] **Step 3: Implement reply generation**

Implement:

- template replies for stub mode
- provider-aware prompt assembly for real model providers
- safe fallback to template replies if provider generation fails

The service should accept:

- latest user input
- message history
- classification result
- chosen policy
- provider name/settings

- [ ] **Step 4: Run the tests to verify they pass**

Run: `cd backend && source /Users/linked/Documents/leader_agent/.venv/bin/activate && python -m pytest tests/test_agent_services.py -k generate_reply -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/app/services/reply_service.py backend/tests/test_agent_services.py
git commit -m "feat: add agent reply generation"
```

### Task 4: Refactor chat orchestration to run the agent workflow

**Files:**
- Modify: `backend/app/services/chat_service.py`
- Modify: `backend/app/services/__init__.py`
- Modify: `backend/tests/test_chat_service.py`
- Create: `backend/tests/test_agent_workflow.py`

- [ ] **Step 1: Write the failing workflow tests**

```python
def test_stream_reply_runs_classifier_policy_and_guardrail(session, conversation):
    chunks = asyncio.run(collect_chunks(stream_reply(session, conversation.id, "快递怎么还没到？")))

    assert "".join(chunks)
    messages = list_messages(session, conversation.id)
    assert messages[-1].role == "assistant"
```

Add a second test that forces a forbidden phrase through the reply path and verifies the stored assistant message is rewritten by the guardrail layer.

- [ ] **Step 2: Run the tests to verify they fail**

Run: `cd backend && source /Users/linked/Documents/leader_agent/.venv/bin/activate && python -m pytest tests/test_agent_workflow.py -v`  
Expected: FAIL because `chat_service` still bypasses the workflow

- [ ] **Step 3: Implement orchestration**

Update `chat_service.stream_reply(...)` to:

1. save the user message
2. classify the latest input
3. choose policy
4. generate reply
5. validate reply
6. stream/store the final assistant reply

Keep current provider error handling, but move provider-specific draft generation into `reply_service`.

- [ ] **Step 4: Run focused backend tests**

Run: `cd backend && source /Users/linked/Documents/leader_agent/.venv/bin/activate && python -m pytest tests/test_agent_services.py tests/test_agent_workflow.py tests/test_chat_service.py -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/app/services backend/tests/test_chat_service.py backend/tests/test_agent_workflow.py
git commit -m "feat: orchestrate minimal agent workflow"
```

## Chunk 3: Documentation and Verification

### Task 5: Update docs and verify the backend behavior

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Write the failing docs expectation**

Add a checklist item in your working notes that README must explain:

- the difference between plain chat and minimal agent mode
- the current workflow stages
- current limitations

- [ ] **Step 2: Update README**

Add a short section describing:

- classifier → policy → reply → guardrail
- why this is a minimal agent
- current limitations such as no tools and no retrieval

- [ ] **Step 3: Run final verification**

Run: `cd backend && source /Users/linked/Documents/leader_agent/.venv/bin/activate && python -m pytest tests/test_agent_services.py tests/test_agent_workflow.py tests/test_chat_service.py tests/test_messages_api.py -v`  
Expected: PASS

Run: `cd backend && python3 -m compileall app tests`  
Expected: PASS

- [ ] **Step 4: Commit**

```bash
git add README.md
git commit -m "docs: explain minimal agent workflow"
```

## Final Verification Checklist

- [ ] Send a logistics-style message and confirm the reply is logistics-specific
- [ ] Send a refund-style message and confirm the reply avoids over-promising
- [ ] Trigger a provider authentication failure and confirm the response stays readable
- [ ] Confirm the assistant reply is stored in the conversation history
- [ ] Confirm the frontend still renders streamed replies without contract changes

## Execution Handoff

Plan complete and saved to `docs/superpowers/plans/2026-04-18-minimal-agent-workflow.md`. Ready to execute?
