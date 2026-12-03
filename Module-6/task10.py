async def build_order_updates(rows):
    """
    Convert raw order rows into websocket-friendly messages.

    Args:
        rows (list): List of dictionaries containing:
            id, status, total_cents, updated_at

    Returns:
        list: Transformed order update dictionaries.
    """
    messages = []

    for row in rows:
        # Skip draft orders
        if row["status"].lower() == "draft":
            continue

        messages.append(
            {
                "order_id": int(row["id"]),
                "status": row["status"].lower(),
                "total": f"{row['total_cents'] / 100:.2f}",
                "updated_at": row["updated_at"],
            }
        )

    return messages

async def main():
    rows = [
        {
            "id": 7,
            "status": "PAID",
            "total_cents": 1250,
            "updated_at": None,
        },
        {
            "id": 8,
            "status": "SHIPPED",
            "total_cents": 3599,
            "updated_at": "2024-05-01T10:15:00",
        },
        {
            "id": 9,
            "status": "DRAFT",
            "total_cents": 1000,
            "updated_at": None,
        },
    ]

    result = await build_order_updates(rows)

    print("Generated Messages:")
    for msg in result:
        print(msg)


if __name__ == "__main__":
    asyncio.run(main())