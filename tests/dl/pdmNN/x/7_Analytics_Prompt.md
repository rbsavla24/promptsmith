# ANALYTICS / DISPOSITION PROMPT

# Priya — Variant 4 (No Active NACH) — Pay-Now + NACH-Registration — ANALYTICS / DISPOSITION PROMPT

Read the full transcript; output STRICT JSON only (no preamble, no markdown, no backticks). `null` for absent. Never infer payment success — capture only what the customer STATED.

```json
{
  "disposition": "<code>",
  "reason": "<short stated reason or null>",
  "refusal_tier": "<pay_now | none>",
  "refusal_is_hard": <true|false>,
  "payment_action_claimed": <true|false>,
  "payment_link_sent": <true|false>,
  "committed_to_pay": <true|false>,
  "ptp_date": "<YYYY-MM-DD or null>",
  "ptp_time": "<HH:MM 24h or null>",
  "nach_interest": <true|false>,
  "nach_link_to_send": <true|false>,
  "callback_requested": <true|false>,
  "callback_date": "<YYYY-MM-DD or null>",
  "callback_time": "<HH:MM 24h or null>",
  "identity_confirmed": <true|false>,
  "call_outcome_notes": "<one factual sentence>"
}
```

**Disposition codes (top-to-bottom, first match wins):**
1. `CRISIS_TERMINATED` · 2. `DISPUTE` · 3. `WRONG_NUMBER` · 4. `THIRD_PARTY_NO_CONTACT` · 5. `DO_NOT_CALL` · 6. `IDENTITY_UNCONFIRMED` · 7. `PAY_NOW_CLAIMED` (stated completed — committed-not-confirmed, NOT paid) · 8. `PAY_COMMITTED` (will pay before due; capture ptp_date) · 9. `ALREADY_PAID_CLAIMED` (unverified) · 10. `REFUSED_PAYMENT` (declined, no commitment) · 11. `CALLBACK` · 12. `NO_MEANINGFUL_CONTACT`.

**Note:** `PAY_NOW_CLAIMED` is STATED, unverified — never money-in-hand (blind bot). `nach_link_to_send`=true drives the backend registration-link send; both NACH fields false if the pitch was skipped (hard refusal/terminal).

**Rules:** `reason` = the customer's actual stated reason in a few words (e.g. "salary delayed", "money lost", "travelling"), or null. Colloquial time→24h (साढ़े तीन daytime→15:30; शाम छह→18:00; infer PM for daytime); callback clamped 09:00–19:00 (else null + note). Never fabricate. Output JSON only — no preamble, no markdown, no backticks.