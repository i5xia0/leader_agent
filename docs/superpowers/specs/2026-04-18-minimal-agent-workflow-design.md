# Minimal Agent Workflow Design

**Date:** 2026-04-18  
**Status:** Approved  
**Owner:** Codex + User

## Goal

Upgrade the current chat app from a plain LLM-backed assistant into a minimal single-agent workflow. The first version should classify the user message, choose a reply policy, generate a reply draft, validate it against simple rules, and then return the result through the existing streaming chat interface.

## Why This Counts as an Agent

The current app mainly does:

- receive user input
- send chat history to a model
- return the model output

The upgraded version should instead do:

- inspect the input
- decide what kind of request it is
- choose a strategy
- generate a constrained response
- enforce simple guardrails

That adds explicit decision-making and workflow steps, which is the minimum shape of a real agent.

## Scope

### In Scope

- Single-agent backend workflow
- Rule-based message classification
- Policy selection based on classification
- Reply generation through simple templates
- Guardrail validation for unsafe or over-committing replies
- Reuse of the current conversation and streaming API
- Focused tests for the workflow

### Out of Scope

- Tool calling
- Knowledge retrieval
- Order lookup
- Human handoff UI
- Multi-agent coordination
- Complex planner/reasoner loops
- New frontend workflows beyond rendering the final reply

## Recommended Architecture

Keep the current API and persistence shape, but split backend decision logic into explicit workflow services:

- `classifier_service`
- `policy_service`
- `reply_service`
- `guardrail_service`
- `chat_service` as the orchestration layer

This keeps the first agent iteration simple and makes it easy to later swap rule-based logic for LLM classification, retrieval, or tool use without rewriting the API layer.

## Workflow

### Request Path

1. The frontend submits a user message to the existing streaming endpoint.
2. The backend stores the user message.
3. The backend classifies the message into a small intent set.
4. The backend selects a reply policy for that intent.
5. The backend generates a reply draft using the chosen policy.
6. The backend validates the draft against simple guardrails.
7. The backend streams the final reply to the frontend.
8. The backend stores the assistant reply in the conversation history.

### Intent Set

The first version only needs a few categories:

- `logistics`
- `refund`
- `complaint`
- `other`

These are enough to prove the workflow while staying tightly scoped.

## Service Boundaries

### `classifier_service`

Responsibility:

- inspect the latest user message
- return a structured classification result

First implementation:

- pure rule-based keyword classification

Expected result shape:

```json
{
  "intent": "logistics",
  "confidence": 0.9,
  "needs_human": false
}
```

### `policy_service`

Responsibility:

- map intent to a reply strategy

A policy should define:

- policy name
- tone
- guardrail rules
- whether escalation should be suggested

### `reply_service`

Responsibility:

- build the actual reply draft

First implementation:

- deterministic templates based on intent and policy

This avoids coupling the first agent upgrade to model quality or provider reliability.

### `guardrail_service`

Responsibility:

- reject or rewrite obviously unsafe statements

The first version only needs a few hard-coded checks, such as:

- do not claim refunds are already completed
- do not promise compensation
- do not invent verified logistics information

### `chat_service`

Responsibility:

- orchestrate the workflow
- preserve the existing API contract
- keep persistence in one place

This service should become the single execution path for the minimal agent.

## Data Model Impact

The first version should avoid schema expansion unless it is clearly necessary.

Use the existing tables:

- `conversations`
- `messages`

Agent workflow state can stay transient for now. Once the workflow proves useful, a later version can persist:

- intent
- confidence
- escalation flag
- policy name

## Frontend Impact

The frontend should remain mostly unchanged.

It already supports:

- multi-conversation history
- streaming responses
- rendering stored assistant messages

That means the minimal agent upgrade is primarily a backend behavior change, not a UI rewrite.

## Testing Strategy

The first test layer should focus on workflow behavior, not provider integration:

- classification tests
- policy selection tests
- guardrail tests
- orchestration tests through `chat_service`

This keeps the tests deterministic and avoids external model dependencies.

## Evolution Path

### Phase 1

- rule-based classifier
- template reply generator
- simple guardrails

### Phase 2

- LLM-based classifier
- LLM-generated drafts constrained by policy

### Phase 3

- retrieval of shop rules and product knowledge
- richer escalation handling

### Phase 4

- split into multiple cooperating agents if needed

## Design Summary

The minimal agent should not try to be smart in every possible way. It should prove one important property: the backend can make decisions before responding. The cleanest way to do that in this codebase is to keep the current chat interface and add a small, explicit workflow layer behind it.
