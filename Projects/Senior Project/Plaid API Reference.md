---
tags:
  - school/senior-project
  - reference/api
aliases:
  - "plaid-api-reference"
---
[[Senior Project]]
# Plaid API — Personal Reference

A working guide to the Plaid API: core concepts, the full Link flow, every product, webhooks, errors, and code examples.

*Last verified against Plaid docs: July 2026*

---

## Table of Contents

1. [What Plaid Is](#what-plaid-is)
2. [Environments & Authentication](#environments--authentication)
3. [Core Concepts & Vocabulary](#core-concepts--vocabulary)
4. [The Link Flow (End-to-End)](#the-link-flow-end-to-end)
5. [Products Reference](#products-reference)
   - [Auth](#auth)
   - [Balance & Balance Plus](#balance--balance-plus)
   - [Transactions](#transactions)
   - [Identity & Identity Match](#identity--identity-match)
   - [Investments](#investments)
   - [Liabilities](#liabilities)
   - [Assets](#assets)
   - [Income](#income)
   - [Transfer (ACH)](#transfer-ach)
   - [Signal](#signal)
   - [Payment Initiation](#payment-initiation-eu)
   - [Identity Verification](#identity-verification)
   - [Monitor / Beacon](#monitor--beacon-fraud)
   - [Enrich](#enrich)
   - [Plaid Check (CRA)](#plaid-check-cra)
   - [Protect](#protect)
6. [Webhooks](#webhooks)
7. [Errors](#errors)
8. [Rate Limits](#rate-limits)
9. [Sandbox Testing](#sandbox-testing)
10. [SDKs & Code Examples](#sdks--code-examples)
11. [Security & Best Practices](#security--best-practices)
12. [Useful Links](#useful-links)

---

## What Plaid Is

Plaid is a financial data infrastructure API. It sits between your app and 12,000+ US, Canadian, and European financial institutions, giving you a single JSON interface for:

- Verifying bank account ownership (Auth)
- Reading balances (Balance)
- Pulling transaction history (Transactions)
- Verifying identity, income, employment, and assets
- Initiating payments (Transfer, Payment Initiation)
- Scoring ACH risk (Signal)
- Generating consumer credit reports (Plaid Check)

The API is JSON over HTTPS (TLS 1.2). All requests are `POST`, all responses are JSON with a `request_id`. Errors are indicated in the body via `error_code` and `error_type` — prefer these to HTTP status codes for application-level branching.

---

## Environments & Authentication

### Two environments

| Environment | URL | Purpose |
|---|---|---|
| Sandbox | `https://sandbox.plaid.com` | Free, unlimited, fake data. Test credentials work here. |
| Production | `https://production.plaid.com` | Real institutions, real users, pay-per-call. Requires approval via Dashboard. |

Items **cannot be moved** between environments.

> Note: The older "Development" environment has been folded into Production for most customers. When starting new, you use Sandbox → Production.

### Authentication

Every API call needs your `client_id` and `secret`. Send them either in the body or as headers:

```
PLAID-CLIENT-ID: your_client_id
PLAID-SECRET: your_environment_secret
Content-Type: application/json
```

You get separate `client_id`/`secret` pairs per environment from the [Plaid Dashboard](https://dashboard.plaid.com/).

**Never expose your secret client-side.** The only tokens that should ever touch a browser are `link_token` and `public_token` — both are short-lived. `access_token`, `client_id`, and `secret` stay on your backend.

---

## Core Concepts & Vocabulary

You have to internalize five nouns before anything else makes sense.

### Item

An **Item** = one login credential set at one institution. If a user logs into Chase and gets access to both a checking and savings account, that's a single Item covering both accounts. Two logins at the same bank = two Items (different `item_id`s).

### Tokens

All Plaid tokens follow the format: `[type]-[environment]-[uuid]`

Example: `access-sandbox-fa1c1234-abcd-1234-5678-000000000001`

| Token | Lifetime | Where it lives | Purpose |
|---|---|---|---|
| `link_token` | 4 hours (30 min in update mode) | Sent to frontend to init Link | Bootstraps a Link session |
| `public_token` | 30 minutes | Returned from Link `onSuccess` | Exchanged for an `access_token` |
| `access_token` | **Does not expire** (can enter error state) | Backend, per Item | Used for all product API calls |
| `item_id` | Permanent | Backend | Stable identifier for an Item |
| `asset_report_token` | Configurable | Backend | Used for Assets product reports |

**Rule of thumb:** store `access_token` alongside your user record in your DB (encrypted at rest). One `access_token` per Item per user.

### Accounts

An Item can have multiple **accounts** (checking, savings, credit card, etc.). Each has an `account_id` (stable per Item), plus metadata like `mask`, `official_name`, `type`, `subtype`.

---

## The Link Flow (End-to-End)

This is the four-step handshake that connects a user's bank to your app. Every product depends on it.

```
   ┌─────────┐          ┌──────────┐          ┌───────┐
   │  Your   │          │   Your   │          │ Plaid │
   │ Client  │          │  Server  │          │  API  │
   └────┬────┘          └─────┬────┘          └───┬───┘
        │                     │                   │
        │ 1. request link     │                   │
        │───────────────────> │                   │
        │                     │ /link/token/create│
        │                     │──────────────────>│
        │                     │  link_token       │
        │                     │<──────────────────│
        │  link_token         │                   │
        │<─────────────────── │                   │
        │                     │                   │
        │ 2. open Plaid Link (user logs into bank)│
        │─────────────────────────────────────────│
        │ 3. onSuccess: public_token              │
        │<────────────────────────────────────────│
        │  public_token       │                   │
        │───────────────────> │                   │
        │                     │ /item/public_token│
        │                     │   /exchange       │
        │                     │──────────────────>│
        │                     │  access_token,    │
        │                     │  item_id          │
        │                     │<──────────────────│
        │                     │ 4. call product   │
        │                     │    endpoints      │
        │                     │──────────────────>│
```

### Step 1 — Create a `link_token` (server)

`POST /link/token/create`

```json
{
  "client_id": "your_client_id",
  "secret": "your_secret",
  "client_name": "Your App Name",
  "user": { "client_user_id": "unique-user-id-in-your-system" },
  "products": ["auth", "transactions"],
  "country_codes": ["US"],
  "language": "en",
  "webhook": "https://yourapp.com/plaid/webhook",
  "redirect_uri": "https://yourapp.com/oauth-return"
}
```

Required fields: `client_id`, `secret`, `client_name`, `user.client_user_id`, `products`, `country_codes`, `language`.

> `user.client_user_id` **must not** contain PII (email, phone). Use a stable internal user ID. Plaid uses it to link Dashboard logs to your user.

### Step 2 — Open Plaid Link (client)

Web (JS):

```js
const handler = Plaid.create({
  token: LINK_TOKEN_FROM_YOUR_SERVER,
  onSuccess: (public_token, metadata) => {
    fetch('/api/plaid/exchange', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ public_token })
    });
  },
  onExit: (err, metadata) => { /* user closed Link */ },
  onEvent: (eventName, metadata) => { /* analytics */ }
});
handler.open();
```

React (via `react-plaid-link`):

```jsx
import { usePlaidLink } from 'react-plaid-link';

const { open, ready } = usePlaidLink({
  token: linkToken,
  onSuccess: (public_token) => sendToBackend(public_token)
});

<button disabled={!ready} onClick={open}>Connect Bank</button>
```

Mobile: use the iOS or Android SDK. Same flow.

**Backend delivery alternative:** Instead of relying on the client to pass `public_token`, you can retrieve it server-side via `/link/token/get` after receiving the `SESSION_FINISHED` webhook. Useful for Hosted Link or Multi-Item Link flows.

### Step 3 — Exchange the `public_token`

`POST /item/public_token/exchange`

```json
{
  "client_id": "your_client_id",
  "secret": "your_secret",
  "public_token": "public-sandbox-xxx"
}
```

Response:

```json
{
  "access_token": "access-sandbox-xxx",
  "item_id": "M5eVJqLnv3tbzdngLDp9FL5OlDNxlNhlZ...",
  "request_id": "Aim3b"
}
```

Store `access_token` + `item_id` server-side, keyed to your user.

### Step 4 — Call product endpoints

You're now free to call product endpoints (`/accounts/get`, `/transactions/sync`, `/auth/get`, etc.) using `access_token`.

### Update mode

When an Item breaks (password change, MFA reset, revoked consent), you'll get an `ITEM_LOGIN_REQUIRED` error. To fix:

1. Call `/link/token/create` with the existing `access_token` in the request → returns a `link_token` for update mode.
2. Open Link with that `link_token`. The user re-authenticates.
3. **No new `public_token` exchange needed.** The `access_token` is the same one after repair.

### OAuth flows (US OAuth banks & EU)

For OAuth banks (Chase, Capital One, etc. in the US; most EU banks under PSD2), the flow adds a redirect step:

- User is bounced to the bank's login page.
- Bank redirects back to your `redirect_uri` (a URL you must whitelist in the Plaid Dashboard).
- Your page re-initializes Link with the same `link_token` + `received_redirect_uri` param to complete the session.

You need:
- A registered `redirect_uri` in the Plaid Dashboard.
- The `redirect_uri` param in `/link/token/create`.
- Client code that handles the return-from-OAuth handoff.

---

## Products Reference

Products are enabled per Item at Link time (via `products`, `optional_products`, or `required_if_supported_products` in `/link/token/create`). Billing generally kicks in when the product is first used on an Item.

### Auth

**What it does:** Returns account & routing numbers (ACH), plus wire, EFT, BACS, or IBAN details depending on region. Used to set up ACH debits/credits.

**Endpoint:** `POST /auth/get`

```json
{
  "client_id": "...",
  "secret": "...",
  "access_token": "access-sandbox-xxx"
}
```

Response includes `numbers.ach` (or `numbers.eft`, `numbers.bacs`, `numbers.international`) with `account`, `routing`, `wire_routing` per account.

**Database Auth (2026):** Verify manually entered account + routing numbers directly against Plaid's network via API — no Link session required. Backend-only flow, useful for offline / non-interactive verification. Endpoint: `/auth/verify`. Early availability — request access via account manager.

### Balance & Balance Plus

**What it does:** Real-time balance snapshot.

**Endpoint:** `POST /accounts/balance/get`

Rate-limited to roughly 5 calls per minute per Item in Production. Cache aggressively.

**Balance Plus** adds risk signals about balance reliability (e.g., is this a real account or a shell) and is used with Transfer and Signal.

### Transactions

**What it does:** Pulls up to 24 months of transaction history, keeps it updated. Depository, credit, and some loan accounts (mortgage, student loan).

**Endpoint (recommended):** `POST /transactions/sync` — cursor-based, delta pulls.

```json
{
  "client_id": "...",
  "secret": "...",
  "access_token": "access-sandbox-xxx",
  "cursor": "hpPJd0DZ8G1EFm...",  // omit on first call
  "count": 500
}
```

Response returns `added`, `modified`, `removed` transactions plus a `next_cursor` and `has_more` flag. Loop while `has_more` is true.

**Legacy endpoint:** `POST /transactions/get` — date-range-based, being phased out. Use `/sync` for new integrations.

**Lifecycle:**
1. On first Link, Plaid starts pulling transactions in the background.
2. `SYNC_UPDATES_AVAILABLE` webhook fires when first batch is ready.
3. Body includes `initial_update_complete` (30 days) and `historical_update_complete` (24 months).
4. Every subsequent update fires another `SYNC_UPDATES_AVAILABLE` webhook.

**Force refresh:** `POST /transactions/refresh` (extra cost) triggers an on-demand pull. Wait for the webhook, then call `/sync`.

**Transaction fields worth knowing:** `transaction_id`, `pending` (boolean — pending transactions become posted 1-5 business days later), `amount` (positive = debit/outflow), `date`, `authorized_date`, `merchant_name`, `personal_finance_category` (Plaid's enriched category), `location`, `payment_channel`.

### Identity & Identity Match

**Identity** (`/identity/get`) — returns name, email, phone, address as they appear on the account statement.

**Identity Match** (`/identity/match`) — you send user-provided identity, Plaid returns a match score against the institution record. Used for KYC / anti-fraud.

### Investments

**Endpoints:**
- `/investments/holdings/get` — current holdings (securities, quantities, prices)
- `/investments/transactions/get` — investment activity (buys, sells, dividends)

Fires `HOLDINGS: DEFAULT_UPDATE` and `INVESTMENTS_TRANSACTIONS: DEFAULT_UPDATE` webhooks when data changes.

**2026 update:** margin loan balances are now returned alongside cash balances for select major US brokerages, enabling net-worth and leverage calculations.

### Liabilities

**Endpoint:** `/liabilities/get`

Returns detailed data on credit cards, student loans, and mortgages: APRs, minimum payments, due dates, payoff amount, origination info.

### Assets

**What it does:** Point-in-time snapshot of accounts + up to 24 months of transactions + balances + account owners, packaged as an "Asset Report." Common in mortgage and lending.

**Flow:**
1. `/asset_report/create` — pass array of `access_tokens` + `days_requested`. Async — Plaid generates the report.
2. Wait for `PRODUCT_READY` webhook.
3. `/asset_report/get` — retrieve JSON report (add `include_insights: true` for enriched data).
4. `/asset_report/pdf/get` — download a PDF version.
5. `/asset_report/audit_copy/create` — share with GSEs / auditors.
6. `/asset_report/remove` when done.

### Income

Three sub-products, distinct flows:

**Bank Income** — pulls & analyzes income streams from transaction history.
- Endpoint: `/credit/bank_income/get`
- Requires user to complete an Income Link flow.

**Payroll Income** — direct integration with payroll providers (ADP, Gusto, etc.).
- User logs into their payroll provider through Link.
- Endpoints: `/credit/payroll_income/get`, `/credit/employment/get`.

**Document Income** — user uploads paystubs / W-2s / 1099s; Plaid OCRs and structures the data.
- Endpoint: `/credit/payroll_income/get` (same endpoint, different flow).

All Income variants sit behind Plaid's Consumer Report Agency (CRA) framework — as of March 3, 2026, `consumer_report_permissible_purpose` is a **required** field in `/link/token/create` when creating a Link token for any Consumer Report product.

### Transfer (ACH)

**What it does:** ACH origination — you can debit and credit user bank accounts, running through Plaid's rails.

**Setup requires:** a Plaid Ledger (funding account) that you fund and reconcile against.

**Endpoints (high level):**
- `/transfer/authorization/create` — get a risk decision + authorization for a transfer.
- `/transfer/create` — actually initiate the transfer, using the `authorization_id`.
- `/transfer/get`, `/transfer/list` — status / history.
- `/transfer/cancel` — cancel pending transfers.
- `/transfer/refund/create` — refund completed transfers.
- Ledger endpoints: `/transfer/ledger/deposit`, `/transfer/ledger/withdraw`, `/transfer/ledger/get`.

**Same-day ACH cutoff:** as of early February 2026, moved from 3:30pm ET to **3:00pm ET**. Standard ACH still settles next business day.

**Webhooks:** `TRANSFER_EVENTS_UPDATE` — poll `/transfer/event/sync` after receiving this.

### Signal

**What it does:** ML-driven risk score for ACH transactions. Predicts likelihood of return (NSF, unauthorized, etc.) so you can approve, hold, or reject transfers.

**Endpoints:**
- `/signal/evaluate` — pass client-side transaction context, get back scores (`customer_initiated_return_risk`, `bank_initiated_return_risk`).
- `/signal/decision/report` — tell Signal whether you accepted / declined the transaction (feeds the model).
- `/signal/return/report` — tell Signal about actual returns.

**Signal Rules (2026):** you can now build institution-specific rules in the Dashboard, layered on top of the ML score. Available for both Balance-only and Transaction Score rulesets. All customers can prototype rules in Sandbox before Production approval.

### Payment Initiation (EU)

**What it does:** PSD2-compliant open banking payments in the EU/UK. User authorizes a payment directly from their bank.

**Flow:**
1. `/payment_initiation/recipient/create` — recipient one-time setup.
2. `/payment_initiation/payment/create` — set up the payment.
3. Pass `payment_initiation.payment_id` into `/link/token/create`.
4. User goes through Link → authorizes at their bank.
5. `/payment_initiation/payment/get` — check status.
6. `PAYMENT_STATUS_UPDATE` webhook for state transitions.

Supports single payments, standing orders (recurring), and BACS/SEPA/Faster Payments rails.

### Identity Verification

**What it does:** Full KYC — document verification (ID capture + selfie), watchlist screening, address verification. Separate from bank-account-linked Identity.

**Flow:** Create a session via `/identity_verification/create` (or embed via Link with `identity_verification` in products). User completes flow. Retrieve results via `/identity_verification/get` or the `IDENTITY_VERIFICATION.STATUS_UPDATED` webhook.

Does not produce an `access_token` — this product uses `user_token` (see New User APIs below).

### Monitor / Beacon (fraud)

**Beacon** — a shared fraud network across Plaid customers. Report fraud events, screen new users against reports from other Plaid customers.

- `/beacon/user/create`, `/beacon/user/review`, `/beacon/report/create`, `/beacon/user/get`.

**Monitor** — continuous watchlist screening (OFAC, PEP, adverse media) with periodic re-screening.

### Enrich

**What it does:** Send Plaid raw transactions (from your own data or another source), get back Plaid-quality enrichment: merchant, category, logo, location, recurring transaction flags.

**Endpoint:** `/transactions/enrich` — stateless, no Link required.

### Plaid Check (CRA)

Plaid's Consumer Reporting Agency products. Regulated under FCRA; requires user consent for a defined **permissible purpose**.

**Report types:**
- Base Report — cash flow-based credit report from bank transactions.
- Income Insights — verified income summary.
- Partner Insights — third-party scores (Prism CashScore v4.1 supported as of 2026).
- Cash Flow Insights — spending, savings, obligations breakdown.
- Network Insights — insights from Plaid's cross-institution network.

**Flow:**
1. Create user via New User API (`/user/create`).
2. Include `consumer_report_permissible_purpose` in `/link/token/create` (**required as of March 3, 2026**).
3. User links Item(s) via Link.
4. `/cra/check_report/create` — trigger report generation.
5. Wait for `CHECK_REPORT_READY` (or `CHECK_REPORT_FAILED`) webhook.
6. `/cra/check_report/base_report/get`, `/cra/check_report/income_insights/get`, etc.

**Migration note (April 2026):** Legacy CRA User APIs are optional-migrate to New User APIs. Migration is at your own pace; legacy remains supported.

### Protect

Plaid's newer fraud product — moved from beta to early availability in early 2026. Available to Identity Verification customers as a dashboard preview. Contact your account manager for API access.

---

## Webhooks

Plaid pushes state changes to a webhook URL you register in `/link/token/create` (or in the Dashboard for some products like Transfer, Payment Initiation, Monitor, and Identity Verification).

### Setup

Provide a public HTTPS endpoint that accepts `POST` with a JSON body. Plaid sends from a small set of documented IPs (subject to change — verify via signature instead of IP allowlist).

### Delivery guarantees

- **Timeout:** 10 seconds. Non-200 responses count as failed delivery.
- **Retries:** up to 24 hours, exponential backoff starting at 30 seconds, each retry 4× the previous delay.
- **Auto-pause:** if your endpoint rejects >90% of webhooks over 24 hours, Plaid stops retrying to protect you.
- **429 handling:** Plaid honors `Retry-After` up to 4 hours max.

### Verification

Verify webhooks are actually from Plaid using JWTs:
1. Extract the `plaid-verification` header (a JWT).
2. Get the key ID (`kid`) from the JWT header.
3. Fetch the corresponding public key via `/webhook_verification_key/get`.
4. Verify the JWT signature; check `iat` (issued-at) is within 5 minutes; verify the SHA-256 of the request body matches the JWT's `request_body_sha256` claim.

Cache verification keys — they rotate but not often.

### Design principles

- **Fast receiver:** enqueue and 200 immediately. Do the heavy work async.
- **Idempotent processing:** you can and will get duplicate webhooks.
- **No ordering guarantees:** design state machines that don't depend on order.
- **Fallback polling:** if you miss the 24-hour retry window, you need to be able to reconcile via direct API calls (e.g., `/transactions/sync` from your last cursor).

### Common webhook types

| Webhook | When it fires |
|---|---|
| `TRANSACTIONS: SYNC_UPDATES_AVAILABLE` | New/modified/removed transactions available. Call `/transactions/sync`. |
| `TRANSACTIONS: INITIAL_UPDATE` | First 30 days of transactions ready. |
| `TRANSACTIONS: HISTORICAL_UPDATE` | Full 24 months ready. |
| `TRANSACTIONS: TRANSACTIONS_REMOVED` | Transactions deleted (often pending → posted). |
| `ITEM: ERROR` | Item entered error state. Body includes the error object. |
| `ITEM: PENDING_EXPIRATION` | User consent expires in 7 days (mostly EU/OAuth). |
| `ITEM: USER_PERMISSION_REVOKED` | User revoked access via Plaid Portal. |
| `ITEM: LOGIN_REPAIRED` | Item exited `ITEM_LOGIN_REQUIRED` state without update mode. |
| `ITEM: WEBHOOK_UPDATE_ACKNOWLEDGED` | Confirmation of `/item/webhook/update`. |
| `HOLDINGS: DEFAULT_UPDATE` | Investment holdings changed. |
| `INVESTMENTS_TRANSACTIONS: DEFAULT_UPDATE` | Investment transactions changed. |
| `LIABILITIES: DEFAULT_UPDATE` | Liability info changed. |
| `ASSETS: PRODUCT_READY` | Asset Report generated. |
| `AUTH: AUTOMATICALLY_VERIFIED` | Micro-deposit Item auto-verified. |
| `AUTH: VERIFICATION_EXPIRED` | Micro-deposit verification window closed. |
| `TRANSFER_EVENTS_UPDATE` | Poll `/transfer/event/sync`. |
| `PAYMENT_STATUS_UPDATE` | Payment Initiation status changed. |
| `CHECK_REPORT_READY` / `CHECK_REPORT_FAILED` | Plaid Check report generation done. |
| `IDENTITY_VERIFICATION.STATUS_UPDATED` | IDV session state changed. |
| `SESSION_FINISHED` | Opt-in — Link session complete. Fetch `public_token` server-side. |

### Webhook payload shape

```json
{
  "webhook_type": "TRANSACTIONS",
  "webhook_code": "SYNC_UPDATES_AVAILABLE",
  "item_id": "wz666MBjYWTp2PDzzggYhM6oWWmBb...",
  "initial_update_complete": true,
  "historical_update_complete": false,
  "environment": "production"
}
```

Item error webhooks include a nested `error` object with the same `error_type`/`error_code`/`error_message` shape as API errors.

---

## Errors

### Error object shape

```json
{
  "error_type": "ITEM_ERROR",
  "error_code": "ITEM_LOGIN_REQUIRED",
  "error_message": "the login details of this item have changed...",
  "display_message": "The credentials for this account have expired...",
  "request_id": "HNTDNrA8F1shFEW",
  "status": 400
}
```

- **`error_type`** — broad category, programmatically safe.
- **`error_code`** — specific code, programmatically safe.
- **`error_message`** — developer-facing, human readable, can change.
- **`display_message`** — user-facing string (null if not appropriate to show).
- **`request_id`** — always include this when contacting support.

### Error types

`INVALID_REQUEST`, `INVALID_RESULT`, `INVALID_INPUT`, `INSTITUTION_ERROR`, `RATE_LIMIT_EXCEEDED`, `API_ERROR`, `ITEM_ERROR`, `ASSET_REPORT_ERROR`, `RECAPTCHA_ERROR`, `OAUTH_ERROR`, `PAYMENT_ERROR`, `BANK_TRANSFER_ERROR`, `INCOME_VERIFICATION_ERROR`, `MICRODEPOSITS_ERROR`, `SANDBOX_ERROR`, `PARTNER_ERROR`, `SIGNAL_ERROR`, `TRANSACTIONS_ERROR`, `TRANSFER_ERROR`, `CHECK_REPORT_ERROR`, `CONSUMER_REPORT_ERROR`, `USER_ERROR`.

### Errors you must handle

| Code | Type | Meaning | What to do |
|---|---|---|---|
| `ITEM_LOGIN_REQUIRED` | `ITEM_ERROR` | Credentials, MFA, or consent changed. | Send user through update mode. Listen for `LOGIN_REPAIRED` webhook. |
| `PENDING_EXPIRATION` | `ITEM_ERROR` | Consent expires in 7 days (mostly OAuth/EU). | Prompt user to reconnect via update mode. |
| `USER_PERMISSION_REVOKED` | `ITEM_ERROR` | User revoked via Plaid Portal. | Remove Item, prompt re-link. |
| `PRODUCT_NOT_READY` | `ITEM_ERROR` | Data not yet available (esp. Transactions, IDV). | Wait for the relevant webhook, then retry. Also returned by some 500s that used to be errors (as of 2026). |
| `PRODUCT_NOT_ENABLED` | `ITEM_ERROR` | Product wasn't requested at Link time. | Re-link or upgrade product on Item. |
| `INVALID_CREDENTIALS` | `ITEM_ERROR` | Wrong password. | Link handles this in-flow; only reaches you if bypassed. |
| `NO_ACCOUNTS` | `ITEM_ERROR` | User has no accounts of the required subtype. | Prompt user to link a different institution. |
| `RATE_LIMIT_EXCEEDED` | `RATE_LIMIT_EXCEEDED` | Too many calls. | Back off; check per-Item and per-client limits. |
| `INSTITUTION_DOWN` / `INSTITUTION_NOT_AVAILABLE` | `INSTITUTION_ERROR` | Bank is down or unreachable. | Retry with backoff; check `status.plaid.com`. |
| `INTERNAL_SERVER_ERROR` | `API_ERROR` | Plaid-side transient. | Retry with backoff. Include `request_id` if you file a ticket. |
| `INVALID_ACCESS_TOKEN` | `INVALID_INPUT` | Bad or wrong-env token. | Check you're using the right token in the right environment. |
| `INVALID_LINK_TOKEN` | `INVALID_INPUT` | Expired or malformed. | Regenerate. |

### OAuth-specific `error.reason` values

For OAuth Items, error objects can include a `reason` field:
- `OAUTH_INVALID_TOKEN` — user's OAuth token was invalidated.
- `OAUTH_CONSENT_EXPIRED` — consent lapsed.
- `OAUTH_USER_REVOKED` — user revoked in bank's UI.

All three resolve via update mode.

---

## Rate Limits

Plaid rate-limits per Item per endpoint, plus client-wide limits on heavy endpoints.

Ballparks (Production; Sandbox is more permissive):

| Endpoint | Per-Item limit |
|---|---|
| `/accounts/balance/get` | ~5/min |
| `/identity/get` | ~10/min |
| `/investments/holdings/get` | ~10/min |
| `/transactions/get`, `/transactions/sync` | Higher; still don't hammer |

**Practical rules:**
- Never call Plaid from a user-facing synchronous request path if you can help it — cache aggressively.
- Drive updates via webhooks, not polling.
- Cache balance for at least a few minutes.
- Batch work and back off exponentially on 429s.

Rate limit exceedance returns `error_type: RATE_LIMIT_EXCEEDED` with `error_code: RATE_LIMIT`.

---

## Sandbox Testing

Sandbox uses fake institutions with fake data — free and unlimited.

### Test credentials

Default: `user_good` / `pass_good` — succeeds with no MFA.

Other users:
- `user_good` / `mfa_device` — SMS MFA challenge.
- `user_custom` / `<JSON config>` — highly configurable; drive specific errors, transaction patterns, income streams.

Example — force `ITEM_LOGIN_REQUIRED`:
```
username: user_custom
password: {"force_error": "ITEM_LOGIN_REQUIRED"}
```

### Bypass Link entirely

`POST /sandbox/public_token/create` — get a `public_token` without a browser:

```json
{
  "client_id": "...",
  "secret": "...",
  "institution_id": "ins_109508",
  "initial_products": ["auth", "transactions"]
}
```

Then exchange for an `access_token`. Great for CI / integration tests.

### Simulate state changes

- `/sandbox/item/reset_login` — flip Item into `ITEM_LOGIN_REQUIRED` state to test update mode.
- `/sandbox/item/fire_webhook` — manually fire a webhook.
- `/sandbox/transfer/simulate` — simulate transfer state changes.
- `/sandbox/transfer/ledger/deposit/simulate` — fake fund your test Plaid Ledger.
- `/sandbox/income/fire_webhook`, etc.

### Sample institutions

- `ins_109508` — First Platypus Bank (typical non-OAuth US bank)
- `ins_109509` — First Gingham Credit Union
- `ins_43` — OAuth institution simulation

Sandbox institution IDs are stable and documented; you can also match on institution properties (`oauth: true`, etc.) via `/institutions/search` or `/institutions/get`.

---

## SDKs & Code Examples

### Official SDKs

| Language | Package |
|---|---|
| Node.js | `plaid` (npm) |
| Python | `plaid-python` |
| Ruby | `plaid` (gem) |
| Java | `plaid-java` |
| Go | `plaid-go` |

Plus a published OpenAPI spec you can plug into any code generator.

### Node.js — full example

```js
import { Configuration, PlaidApi, PlaidEnvironments, Products, CountryCode } from 'plaid';

const client = new PlaidApi(new Configuration({
  basePath: PlaidEnvironments[process.env.PLAID_ENV || 'sandbox'],
  baseOptions: {
    headers: {
      'PLAID-CLIENT-ID': process.env.PLAID_CLIENT_ID,
      'PLAID-SECRET':    process.env.PLAID_SECRET,
    }
  }
}));

// 1. Create a link_token
async function createLinkToken(userId) {
  const res = await client.linkTokenCreate({
    user: { client_user_id: userId },
    client_name: 'My App',
    products: [Products.Auth, Products.Transactions],
    country_codes: [CountryCode.Us],
    language: 'en',
    webhook: 'https://myapp.com/plaid/webhook',
  });
  return res.data.link_token;
}

// 2. Exchange the public_token
async function exchangePublicToken(publicToken) {
  const res = await client.itemPublicTokenExchange({ public_token: publicToken });
  return { accessToken: res.data.access_token, itemId: res.data.item_id };
}

// 3. Pull Auth data
async function getAuth(accessToken) {
  const res = await client.authGet({ access_token: accessToken });
  return res.data; // accounts + numbers
}

// 4. Sync transactions incrementally
async function syncAll(accessToken, cursor = null) {
  let added = [], modified = [], removed = [], nextCursor = cursor;
  while (true) {
    const res = await client.transactionsSync({
      access_token: accessToken,
      cursor: nextCursor ?? undefined,
      count: 500,
    });
    added.push(...res.data.added);
    modified.push(...res.data.modified);
    removed.push(...res.data.removed);
    nextCursor = res.data.next_cursor;
    if (!res.data.has_more) break;
  }
  return { added, modified, removed, cursor: nextCursor };
}
```

### Python — quick example

```python
from plaid.api import plaid_api
from plaid.model.link_token_create_request import LinkTokenCreateRequest
from plaid.model.link_token_create_request_user import LinkTokenCreateRequestUser
from plaid.model.products import Products
from plaid.model.country_code import CountryCode
from plaid.configuration import Configuration
from plaid.api_client import ApiClient

config = Configuration(
    host="https://sandbox.plaid.com",
    api_key={"clientId": PLAID_CLIENT_ID, "secret": PLAID_SECRET}
)
client = plaid_api.PlaidApi(ApiClient(config))

req = LinkTokenCreateRequest(
    user=LinkTokenCreateRequestUser(client_user_id="user-123"),
    client_name="My App",
    products=[Products("auth"), Products("transactions")],
    country_codes=[CountryCode("US")],
    language="en",
)
link_token = client.link_token_create(req).link_token
```

### cURL — the essentials

```bash
# Create link token
curl -X POST https://sandbox.plaid.com/link/token/create \
  -H "Content-Type: application/json" \
  -d '{
    "client_id":"...","secret":"...",
    "user":{"client_user_id":"user-123"},
    "client_name":"My App",
    "products":["auth","transactions"],
    "country_codes":["US"],"language":"en"
  }'

# Exchange public token
curl -X POST https://sandbox.plaid.com/item/public_token/exchange \
  -H "Content-Type: application/json" \
  -d '{"client_id":"...","secret":"...","public_token":"public-sandbox-xxx"}'

# Get accounts
curl -X POST https://sandbox.plaid.com/accounts/get \
  -H "Content-Type: application/json" \
  -d '{"client_id":"...","secret":"...","access_token":"access-sandbox-xxx"}'
```

---

## Security & Best Practices

### Secrets management

- Store `client_id` and `secret` in a secrets manager (Vault, AWS Secrets Manager, etc.), never in code or client bundles.
- Rotate the `secret` periodically via the Dashboard.
- Use separate credentials per environment.

### Token storage

- `access_token`s live on the server, encrypted at rest.
- Never send `access_token`, `client_id`, or `secret` to a browser or mobile client.
- `public_token` and `link_token` are OK client-side (they're short-lived and scoped).

### Webhook security

- Always verify the `plaid-verification` JWT before trusting a webhook.
- Cache verification keys; rotate on failed verification.
- Enforce HTTPS on your webhook endpoint.
- Rate-limit your own webhook endpoint to shed load if attacked.

### Duplicate Items

If a user re-links the same institution, you get a *new* Item with a new `access_token`. This doubles your billing and confuses users. Prevent via:
- Check for existing Items on the same `institution_id` for the user before opening Link.
- Compare account fingerprints (mask + subtype + owner name) if re-linking is legitimate.

### Data hygiene

- Field lengths returned by Plaid are unbounded — treat 280 characters as a practical maximum but don't hard-truncate at that limit in your schema.
- Currency values are decimals in the account's currency. Some (crypto) exceed 2 decimal places.
- Positive `amount` = money leaving the account (debit). Negative = money in.

### Consent & compliance

- For US Consumer Report products, `consumer_report_permissible_purpose` is required in `/link/token/create` as of March 3, 2026.
- For EU/UK PSD2, consent expires every 90 days (institution-dependent). Handle `PENDING_EXPIRATION` webhooks.
- If a user revokes consent, remove the Item via `/item/remove` — you'll be billed if you keep it around.

---

## Useful Links

- **Docs home:** https://plaid.com/docs/
- **API reference:** https://plaid.com/docs/api/
- **Products overview:** https://plaid.com/products/
- **Errors reference:** https://plaid.com/docs/errors/
- **Webhooks reference:** https://plaid.com/docs/api/webhooks/
- **Link overview:** https://plaid.com/docs/link/
- **Sandbox docs:** https://plaid.com/docs/sandbox/
- **Changelog:** https://plaid.com/docs/changelog/
- **Dashboard:** https://dashboard.plaid.com/
- **API status:** https://status.plaid.com/
- **Support:** submit tickets via Dashboard; always include `request_id`, `item_id`, and `link_session_id` where relevant.

---

*This doc reflects Plaid's API as of mid-2026. Products, endpoints, and pricing change — cross-check with the official changelog before shipping anything.*

---
### Related
- **Hub:** [[Senior Project]]
