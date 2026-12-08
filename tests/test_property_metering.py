import pytest

from src.property_metering import UsageBatch, UsageEvent, meter


def test_customer_batch_counts_supported_property_usage() -> None:
    result = meter(
        UsageBatch(
            customer_id="customer-42",
            property_id="building-7",
            events=(
                UsageEvent("maintenance_request", "request-1"),
                UsageEvent("tenant_document", "lease-1"),
                UsageEvent("inspection_reminder", "inspection-1"),
            ),
        )
    )
    assert result.units == 3
    assert result.customer_id == "customer-42"
    assert result.idempotency_key.startswith("property-usage:customer-42")


def test_unknown_usage_kind_is_rejected() -> None:
    with pytest.raises(ValueError, match="unsupported usage kind"):
        meter(UsageBatch("customer-42", "building-7", (UsageEvent("unknown", "x"),)))
