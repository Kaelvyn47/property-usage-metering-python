from dataclasses import dataclass
from typing import Literal

UsageKind = Literal["maintenance_request", "tenant_document", "inspection_reminder"]


@dataclass(frozen=True)
class UsageEvent:
    kind: UsageKind
    resource_id: str


@dataclass(frozen=True)
class UsageBatch:
    customer_id: str
    property_id: str
    events: tuple[UsageEvent, ...]


@dataclass(frozen=True)
class MeteredUsage:
    customer_id: str
    property_id: str
    units: int
    idempotency_key: str


class PropertyUsageMeter:
    allowed_kinds = {"maintenance_request", "tenant_document", "inspection_reminder"}

    def meter(self, batch: UsageBatch) -> MeteredUsage:
        if not batch.customer_id or not batch.property_id:
            raise ValueError("customer_id and property_id are required")
        if not batch.events:
            raise ValueError("at least one usage event is required")
        for event in batch.events:
            if event.kind not in self.allowed_kinds:
                raise ValueError(f"unsupported usage kind: {event.kind}")
            if not event.resource_id:
                raise ValueError("resource_id is required")
        identity = ":".join([batch.customer_id, batch.property_id, *(event.resource_id for event in batch.events)])
        return MeteredUsage(
            customer_id=batch.customer_id,
            property_id=batch.property_id,
            units=len(batch.events),
            idempotency_key=f"property-usage:{identity}",
        )


def meter(batch: UsageBatch) -> MeteredUsage:
    return PropertyUsageMeter().meter(batch)
