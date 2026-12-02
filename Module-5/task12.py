"""
Module 5 - Task 12 (multiple choice): answer is B

Specific handlers: less noisy logging, targeted recovery, easier to reason
about - at the cost of more code and a (negligible) bit of extra
exception-type matching. Speed is never the reason to choose them.

Run:  python task12.py   (pure Python demo)
"""

logged = []


def upload_broad(kind):
    try:
        raise {"missing": FileNotFoundError, "perm": PermissionError, "invalid": ValueError}[kind]("x")
    except Exception as exc:  # everything is logged the same way
        logged.append(f"DB LOG: {type(exc).__name__}")
        return "error"


def upload_specific(kind):
    try:
        raise {"missing": FileNotFoundError, "perm": PermissionError, "invalid": ValueError}[kind]("x")
    except FileNotFoundError:
        return "ask the user to re-upload"  # recoverable, nothing logged
    except PermissionError:
        logged.append("DB LOG: PermissionError")  # worth recording
        return "permission problem"
    except ValueError:
        return "show validation message"  # user mistake, nothing logged


if __name__ == "__main__":
    for kind in ("missing", "perm", "invalid"):
        upload_broad(kind)
    broad = list(logged)
    logged.clear()
    for kind in ("missing", "perm", "invalid"):
        upload_specific(kind)
    print("Broad handler DB writes   :", len(broad), broad)
    print("Specific handler DB writes:", len(logged), logged)
    print("\nAnswer: B (A, C and D wrongly claim a guaranteed/'always' performance win)")
