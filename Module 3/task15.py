import logging
from datetime import datetime
from typing import List, Dict, Any

# Configure logging
logging.basicConfig(
    level=logging.WARNING,
    format="%(levelname)s: %(message)s"
)

def normalize_logs(raw_logs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Validate and normalize user activity logs.

    Args:
        raw_logs: List of raw log dictionaries.

    Returns:
        List of cleaned log records ready for storage.
    """

    normalized_logs = []

    for index, log in enumerate(raw_logs):
        try:
            # Validate required fields
            required_fields = ["timestamp", "user_id", "event_type"]

            missing = [field for field in required_fields if field not in log]
            if missing:
                raise KeyError(f"Missing fields: {', '.join(missing)}")

            # Parse timestamp
            timestamp = log["timestamp"]

            if isinstance(timestamp, str):
                try:
                    parsed_time = datetime.fromisoformat(
                        timestamp.replace("Z", "+00:00")
                    )
                except ValueError:
                    raise ValueError(
                        f"Invalid timestamp format: {timestamp}"
                    )
            elif isinstance(timestamp, datetime):
                parsed_time = timestamp
            else:
                raise ValueError(
                    f"Unsupported timestamp type: {type(timestamp).__name__}"
                )

            # Normalize record
            normalized_record = {
                "timestamp": parsed_time.isoformat(),
                "user_id": str(log["user_id"]),
                "event_type": str(log["event_type"]).upper(),
                "metadata": log.get("metadata", {})
            }

            normalized_logs.append(normalized_record)

        except KeyError as e:
            logging.warning(
                f"Skipping log #{index}: {e}"
            )

        except ValueError as e:
            logging.warning(
                f"Skipping log #{index}: {e}"
            )

        except Exception as e:
            logging.warning(
                f"Unexpected error in log #{index}: {e}"
            )

    return normalized_logs

raw_logs = [
    {
        "timestamp": "2024-01-01T10:00:00",
        "user_id": 101,
        "event_type": "login",
        "metadata": {"ip": "10.0.0.1"}
    },
    {
        "timestamp": "invalid-date",
        "user_id": 102,
        "event_type": "logout"
    },
    {
        "user_id": 103,
        "event_type": "purchase"
    },
    {
        "timestamp": "2024-01-01T11:30:00",
        "user_id": 104,
        "event_type": "purchase",
        "metadata": {"amount": 50}
    }
]

cleaned_logs = normalize_logs(raw_logs)

for log in cleaned_logs:
    print(log)