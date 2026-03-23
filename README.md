# Novita Billing API Test

Diagnostic script to test Novita billing endpoints.

## Issue

When calling `GET https://api.novita.ai/v3/user/balance` and `/v3/billing/usage-based`, we receive inconsistent responses:
- Sometimes: `{"code":404,"reason":"FUSION_MODEL_NOT_FOUND","message":"fusion model not found"}`
- Sometimes: `{"code":403,"reason":"NOT_ENOUGH_BUDGET","message":"insufficient budget"}`

The LLM inference API (`/openai/v1/chat/completions`) works correctly with the same key.

## Suspected Cause

`api.novita.ai` appears to route some `/v3` requests to the LLM inference proxy instead of the billing service, causing `FUSION_MODEL_NOT_FOUND` (a model inference error) on what should be a billing endpoint.

## Test Account

- Email: `aitist.dev@gmail.com`
- User ID: `5918c2f7-3988-4efe-954c-6b025bb8d203`

## Usage

```bash
export NOVITA_API_KEY=sk_xxx
python3 test_billing.py
```

## Output (2026-03-23)

```
TEST: User Balance
URL:  GET https://api.novita.ai/v3/user/balance
HTTP: 404
Body: {"code":404,"reason":"FUSION_MODEL_NOT_FOUND","message":"fusion model not found"}

TEST: LLM Key Validation
HTTP: 200
✅ API key is valid for LLM inference
```

## Full Test Output (2026-03-23 14:42 UTC)

```
Testing Novita Billing API
Key: sk_RlPbMnA...Z9a8

TEST: User Balance
URL:  GET https://api.novita.ai/v3/user/balance
HTTP: 404
Body: {"code":404,"reason":"FUSION_MODEL_NOT_FOUND","message":"fusion model not found","metadata":{"trace_id":"5eca82de6a77536e6ebc9278aeaec1e1"}}

TEST: LLM Usage (30d, daily)
HTTP: 404
Body: {"code":404,"reason":"FUSION_MODEL_NOT_FOUND","message":"fusion model not found"}

TEST: Monthly Bill
HTTP: 404
Body: {"code":404,"reason":"FUSION_MODEL_NOT_FOUND","message":"fusion model not found"}

TEST: LLM Key Validation
HTTP: 200
LLM response: How can I assist you
✅ API key is valid for LLM inference
```

**Note:** Occasionally the balance endpoint returns `HTTP 403 NOT_ENOUGH_BUDGET` instead of the 404 above — behavior is inconsistent across requests (load balancer routing issue suspected).
