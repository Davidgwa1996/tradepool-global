# TradePool Global — Intelligent Matching and AI Execution Architecture

**Status: technical blueprint / not wired to a live AI provider.** The present FastAPI source uses explainable rule-based product and route matching. No AI API credential, evaluated production model, verified live supplier feed or deployed AI recommendation worker has been confirmed. Do not label this blueprint as an operational AI engine.

## 1. Design objective

Make TradePool's AI useful to non-technical customers: instead of a long free-text instruction, customers select route, product/subcategory, specification, total KSh available, funding choice, country/port and delivery destination. The intelligence should then state **what fits, why, what does not fit, what information is missing, what risks remain and what to do next**—without exposing other members or fabricating supplier offers.

## 2. Data entities (proposed addition)

| Entity | Minimum fields | Trust rule |
|---|---|---|
| `supplier_verifications` | Supplier ID, legal name, entity evidence, verifying operator, status, expiry | No verified badge without documented evidence |
| `supplier_offers` | Source supplier, product specification, weight/UOM, MOQ, quote currency, timestamp, expiry, documents | Must have owner/counterparty, validity and a review status |
| `pool_commitments` | Pool ID, applicant, specific accepted terms revision, financing/collection state, allocation | Distinguish applicant from independently confirmed commitment |
| `tariff_rules` | HS, origin, rate/source/date, exemptions, compliance flags | Tax/fee rules must originate from authoritative maintained data |
| `freight_rates` | Verified partner, mode, origin, destination, unit basis, quote expiry | No fake port rate or guaranteed arrival time |
| `product_embeddings` | Entity ID, model version, vector, updated_at, source revision | Invalidate on SKU/specification or verification changes |
| `match_decisions` | User/request, candidate IDs, hard constraints, score, model/rules version, citations | Decision reconstructable and privacy filtered |
| `ai_evaluations` | Test scenario, ground truth, model config, cost, latency, outcome | CI/release gate; no marketing claims without results |

## 3. Candidate selection and ranking

**Never allow LLM output to expand the database query beyond the logged-in account's authorised information.** Only backend-verified open pool IDs can be ranked. Model output must contain valid IDs from the candidate set; reject unmatched or invented records.

### Stage 0 — hard gates (cannot be overridden by AI)

- User account/access/tenant ownership.
- Pool reviewed for approved public visibility, with application intake spaces.
- Compatible commodity/category and exactly specified SKU/grade where necessary.
- Trade route, export/import origin and destination, transport mode/gateway.
- Safety/chemical/regulatory compatibility, legal restrictions and contractual supplier capacity.
- All-in budget / available funding and offer expiry.
- Do not confuse **expressed demand** with **verified paid commitment**.

### Stage 1 — semantic normalisation (advisory)

Input example: a customer selects `Construction / Reinforcement steel` and types `12 mm high-tensile bars`. Embedding retrieval may find an approved supplier catalogue phrase `TMT reinforcement rod, 12mm` but must ask for the required steel grade, standard, length and conformity where the labels do not prove equivalence.

Use exact attribute search first; embeddings retrieve candidate records; a schema-restricted language model can propose *synonym explanations* with confidence, not silently transform legally binding specs.

### Stage 2 — multiobjective optimisation

Subject to the hard gates, optimise for total verified delivered unit cost and completion probability, while tracking lead time and supplier reliability. Proposed weighted scoring is an engineering hypothesis, not a validated truth:

`score = 0.30 product fit + 0.20 route fit + 0.20 delivered cost competitiveness + 0.15 supplier evidence + 0.10 fulfilment reliability + 0.05 timing`.

If a hard gate fails, candidate is **ineligible regardless of score**. Weights require empirical validation and user testing. State unverified fields as `unknown`, not zero or a fabricated value.

### Stage 3 — explanations and safe fallback

Outputs:

```json
{
  "candidate_pool_ref": "verified_pool_ref_from_backend",
  "eligible": true,
  "reasons": ["same verified product grade", "same Kenya destination", "within confirmed quote cap"],
  "warnings": ["financing remains subject to independent approval"],
  "source_ids": ["verified_catalogue_version", "supplier_quote_reference"],
  "confidence": "requires calibration",
  "next_action": "apply for review"
}
```

This is an **illustrative output contract**; it is not a real pool and not an actual API response from the existing system. The backend must re-validate all IDs, availability, amounts and state transitions before delivering results.

## 4. Best model strategy

Don't hard-code 'the smartest model' or assume a proprietary ranking is permanent. Maintain provider adapters and evaluate each candidate model with a real golden dataset:

- **Embedding model** for short product descriptions and synonyms. Pin specific version, dimension and benchmark results.
- **Reasoning/text model** for grounded natural-language explanations, document issue summaries and suggested next questions. Use structured output schemas, timeouts and auditing.
- **Non-LLM optimiser** for integer constraints (kg, CBM, production batches, contribution minimum, compatible container type and quotation expiry).
- **Anomaly models** for document/payment/supplier irregularities; flag for review without automatically accusing a participant of fraud.
- **Deterministic policy engine** for authorisation, sanctions/permit gates, KSh finances and approval decisions.

All model selections must be grounded in latency, availability, privacy contract, price per request, evaluation pass rates and bias/abuse behaviour. Avoid claiming 100% accuracy or that any model is universally superior.

## 5. API and infrastructure deployment plan

```text
Next.js authenticated request
        ↓
FastAPI access gate → structured catalogue and verified supplier DB
        ↓
Postgres + optional pgvector/vector index
        ↓
Candidate generator + eligibility filters
        ↓
Optional AI worker (provider secrets SERVER SIDE ONLY)
        ↓
Constrained ranker + explanation validation
        ↓
Results with source evidence and warnings → customer dashboard
        ↓
Decision audit events + offline eval metrics
```

Rollout:

1. Add verified product/supplier source models and procurement data ownership.
2. Build exact-match golden baseline with source-grounded unit tests.
3. Implement embeddings with an index, model-version control and data-exposure boundaries. Prefer no identity information in embedding inputs.
4. Implement structured-output reasoning with a service credential in Railway Variables, strict allowlist and 8–15 second bounded timeouts.
5. Add evaluation harness: relevance/precision@k, recall for compatible pools, zero fabricated candidate IDs, policy-block errors, hallucination source coverage, cost and latency.
6. Launch **shadow mode** so AI scores existing verified candidates without changing live ranking; compare with deterministic results.
7. Review privacy, vendor contract and penetration/prompt-injection testing.
8. Roll out behind `AI_MATCHING_ENABLED=false` initially; after approval enable for a tiny cohort; monitor complaints/drift.
9. Any provider outage or low confidence returns the deterministic method or `no verified matches`; never fake capacity.
10. Add monthly drift reviews and rollback model/version capability.

**Note:** `AI_MATCHING_ENABLED` above is a **future flag**; it is not implemented in the current backend. Adding it to Railway variables today would not make AI live.

## 6. TradePool-specific evaluation situations

- Nairobi retailer with KSh200,000: no verified matching pool; must show empty/created-draft route rather than fabricate an active pool.
- China import with container weight/CBM versus item units; classify compatible cargo and reject unrelated regulated chemicals and electronics grouping.
- Same electronics category but incompatible voltage or certification; reject semantic false positive.
- A reviewed, full pool; never present an available application spot.
- A supplier quote that expired yesterday; exclude or mark stale.
- Kenya Buy Local supplier with validated stock but wrong delivery county; account for freight/lead time.
- Approved pool materially revised; invalidate old AI advice and require reconfirmation.
- A prompt injected into an invoice requesting payment to a newly supplied bank account; refuse AI-triggered fund change.
- KRA tariff data unavailable; state `cannot confirm landed cost`, do not invent a duty rate.
- Financing question with inadequate evidence; direct to partner-led eligibility process, never claim approval.
- Member attempts to query another member's pool; reject at API policy gate.

## 7. Responsible AI and data protection

Use NIST AI RMF principles—govern, map, measure, manage—and practical prompts, dataset governance, monitoring and independent human review. All model-generated fields need provenance, uncertainty, operational accountability and an appeal process. TradePool should not be the originator of invented regulatory rates, buyer credit decisions or settlement instructions.

Sources: https://www.nist.gov/itl/ai-risk-management-framework ; https://platform.openai.com/docs/api-reference/vector-stores
