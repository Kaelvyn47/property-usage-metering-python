import argparse

from .infrai_account_client import InfraiAccountClient
from .property_metering import UsageBatch, UsageEvent, meter


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--read-timeseries", action="store_true")
    args = parser.parse_args()
    batch = UsageBatch(
        customer_id="customer-42",
        property_id="building-7",
        events=(
            UsageEvent("maintenance_request", "request-1"),
            UsageEvent("tenant_document", "lease-1"),
            UsageEvent("inspection_reminder", "inspection-1"),
        ),
    )
    result = meter(batch)
    print(f"{result.customer_id}: {result.units} units ({result.idempotency_key})")
    if args.read_timeseries:
        client = InfraiAccountClient()
        print(client.usage_timeseries(result.customer_id, "2026-01-01", "2026-01-31"))


if __name__ == "__main__":
    main()
