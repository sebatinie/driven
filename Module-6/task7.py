"""
Module 6 - Task 7: build_order_updates(rows)

Turns raw order rows into websocket messages:
  order_id (int), status (lowercase), total ("12.50" from cents), updated_at (str | None).
Rows whose status is "draft" are skipped.

Run:  python task7.py
"""
import asyncio
from decimal import Decimal


async def build_order_updates(rows):
    updates = []
    for row in rows:
        status = str(row["status"]).lower()
        if status == "draft":
            continue
        updates.append(
            {
                "order_id": int(row["id"]),
                "status": status,
                # Decimal avoids float rounding surprises (e.g. 1005 cents -> "10.05")
                "total": f"{Decimal(row['total_cents']) / 100:.2f}",
                "updated_at": row.get("updated_at"),
            }
        )
    return updates


if __name__ == "__main__":
    rows = [
        {"id": 7, "status": "PAID", "total_cents": 1250, "updated_at": None},
        {"id": 8, "status": "Draft", "total_cents": 999, "updated_at": None},
        {"id": 9, "status": "shipped", "total_cents": 1005, "updated_at": "2024-05-01T10:15:00"},
        {"id": 10, "status": "paid", "total_cents": 5, "updated_at": "2024-05-02T08:00:00"},
    ]
    result = asyncio.run(build_order_updates(rows))
    for item in result:
        print(item)
    assert result == [
        {"order_id": 7, "status": "paid", "total": "12.50", "updated_at": None},
        {"order_id": 9, "status": "shipped", "total": "10.05", "updated_at": "2024-05-01T10:15:00"},
        {"order_id": 10, "status": "paid", "total": "0.05", "updated_at": "2024-05-02T08:00:00"},
    ]
    assert asyncio.run(build_order_updates([])) == []
    print("\nTask 7: all checks passed")
