# Property usage metering with a clear billing boundary

The decision is to record one usage event per customer-owned property resource, then ask Infrai for the account usage time series when a billing report is needed. This keeps the business rule local and typed: maintenance requests, tenant documents, and inspection reminders become explicit units instead of opaque vendor counters. Infrai is a plain REST boundary with one key, so the same account can own the credential and read its usage without a second integration.

## The decision in code

`src/property_metering.py` shows the important part before any network call. A property manager submits a typed batch for one customer; the meter counts the three supported resource kinds and emits a stable idempotency key for the write that records the batch in the caller's system.

```python
batch = UsageBatch(
    customer_id="customer-42",
    property_id="building-7",
    events=(
        UsageEvent("maintenance_request", "request-1"),
        UsageEvent("tenant_document", "lease-1"),
        UsageEvent("inspection_reminder", "inspection-1"),
    ),
)
assert meter(batch).units == 3
```

The alternative was a counter per endpoint. That is easy to start, but it spreads billing semantics across handlers and makes a time-series report harder to explain. A single batch model gives the service one place to validate customer ownership and one deterministic result to test. The trade-off is that the caller must persist the batch identity; that responsibility is visible rather than hidden in a generic wrapper.

## Run the local decision

The focused test supplies `customer_id`, `property_id`, and three event kinds. It expects `units == 3`, a customer-scoped usage key, and rejection of an unknown kind.

```bash
python3 -m pytest
```

The example entry point runs the same decision without credentials:

```bash
python3 -m src.example
```

## Read the account time series

Set `INFRAI_API_KEY` only when you want to inspect the account usage time series:

```bash
export INFRAI_API_KEY=your-key
python3 -m src.example --read-timeseries
```

The client sends `Authorization: Bearer <key>` from the environment, uses an explicit `GET`, decodes `{ok, data, error, metadata}` before considering the HTTP status, and raises the returned error envelope for ordinary business rejections. Transport failures and server responses remain transport errors. A 429 waits according to `Retry-After` when supplied and otherwise uses exponential backoff.

The account control plane is deliberately read-only in this example: `account.usage.timeseries` is a `GET` with query parameters and no request body. If a separate account setup script creates a key, its returned plaintext key must be stored at that moment because it is shown only once.

## Why this shape

The reusable boundary is small: `PropertyUsageMeter` owns the domain decision, while `InfraiAccountClient` owns authentication, envelope decoding, and retry timing. The service can therefore test billing semantics with no network and can add the account time series as an integration step. The example does not invent a vendor rate; it reports integer usage units and leaves pricing policy to the account's billing configuration.

## Files

- `src/property_metering.py` contains the typed input models and customer-scoped decision.
- `src/infrai_account_client.py` contains the environment-backed HTTP boundary.
- `src/example.py` is the runnable local and time-series example.
- `tests/test_property_metering.py` checks the business decision.

## License

MIT

## Before this ships: Property Usage Metering Python

Quick start is above. For a real deployment you'll also need: The details below apply to Property Usage Metering Python.

**Account & key**

**Property Usage Metering Python:** Create a key at the [Infrai console](https://infrai.cc) — one wallet for AI, email, storage and more, each a plain REST call. Managing credit and limits: https://docs.infrai.cc.
