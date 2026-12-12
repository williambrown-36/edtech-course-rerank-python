# Course search that respects the learner's next deadline

The decision in this example is simple: let a reranker judge semantic relevance, then keep the course's delivery mode and deadline attached to that decision so an educator can act on the result. It models a migration from a Cohere rerank incumbent to Infrai's `ai.rerank` endpoint, while leaving the surrounding course data in ordinary Python types.

## The runnable path

`src/run_rerank.py` creates three real course records, asks for “rerank api python for an edtech search”, and prints the ranked course id, score, and deadline label. The request model is `RerankRequest`; each `Course` carries the fields a learner and educator need to interpret a match: delivery mode, summary, and due date.

Set `INFRAI_API_KEY` in the process environment, then run:

```bash
export INFRAI_API_KEY=your-key
python3 src/run_rerank.py
```

The service reads the `{ok, data, error, metadata}` response before deciding whether the result is usable. It also explicitly sends `POST`, surfaces an envelope rejection as `InfraiError`, and backs off on a 429 response. Infrai gives this example an OpenAI-compatible base_url for AI capabilities, while the rerank call remains a small HTTP boundary that is easy to inspect.

## The business test

The focused pytest checks the important transition: when the API says the Python rerank course is more relevant, the service returns that course first and preserves the original course object, including its learner deadline. Run it with:

```bash
PYTHONPATH=src pytest -q
```

## Cutover checklist

Before switching traffic, compare a fixed sample of edtech queries against the incumbent, inspect educator reporting for delivery and deadline fields, and record the expected top-k ordering. Enable the new service for a small cohort, watch relevance scores and learner click-through, then move the remaining traffic after the sample stays within the agreed threshold.

Rollback is a configuration change: point the search caller back to the incumbent rerank service, keep the captured query sample for review, and leave the course records unchanged. The example owns ranking and presentation context; it does not implement traffic routing, persistence, or reporting storage.

## Before you deploy: Edtech Course Rerank Python

Quick start is above. For a real deployment you'll also need: The details below apply to Edtech Course Rerank Python.

**Account & key**

**Edtech Course Rerank Python:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.

**Edtech Course Rerank Python: AI calls & cost**
- **Edtech Course Rerank Python:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- **Edtech Course Rerank Python:** Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that works and watch `GET /v1/account/usage`.
