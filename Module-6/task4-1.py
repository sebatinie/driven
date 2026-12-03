"""
Module 6 - Task 3: summarise_events(events)

Per event type: total of non-None amounts (0 if none) and the event count.
Result is ordered by total descending, then type ascending.

Run:  python task3.py
"""


def summarise_events(events):
    summary = {}
    for event in events:
        entry = summary.setdefault(event["type"], {"total": 0, "count": 0})
        entry["count"] += 1
        amount = event.get("amount")
        if amount is not None:
            entry["total"] += amount

    ordered = sorted(summary.items(), key=lambda item: (-item[1]["total"], item[0]))
    return dict(ordered)  # dicts keep insertion order, so this preserves the sort


if __name__ == "__main__":
    events = [
        {"type": "sale", "amount": 10},
        {"type": "refund", "amount": None},
        {"type": "sale", "amount": 5.5},
    ]
    result = summarise_events(events)
    print(result)
    assert result == {"sale": {"total": 15.5, "count": 2}, "refund": {"total": 0, "count": 1}}
    assert list(result) == ["sale", "refund"]

    # tie on total -> alphabetical by type; empty input -> empty dict
    tie = summarise_events([{"type": "b", "amount": 5}, {"type": "a", "amount": 5}, {"type": "c", "amount": 9}])
    assert list(tie) == ["c", "a", "b"], list(tie)
    assert summarise_events([]) == {}
    print("order for tie case:", list(tie))
    print("\nTask 3: all checks passed")
