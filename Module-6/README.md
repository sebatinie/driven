# Module 6 - Django Channels / ASGI

Setup (once):  `pip install -r requirements.txt`   (Python 3.10+)

Run everything:  `python run_all.py`

| Question # (order in doc) | Topic | How to run |
|---|---|---|
| 1 | `broadcast_order_update` | `python task1.py` |
| 2 | `ChatConsumer.receive` | `cd task2 && python run_demo.py` |
| 3 | `summarise_events` | `python task3.py` |
| 4 | MCQ - answer **B** | `python task4.py` |
| 5 | MCQ - answer **A** | `python task5.py` |
| 6 (labelled "8." in the doc) | Fix `OrderConsumer` | `cd task6 && python run_demo.py` |
| 7 (labelled "10.") | `build_order_updates` | `python task7.py` |
| 8 (labelled "11.") | MCQ - answer **C** | `python task8.py` |

The document's own numbering skips from 5 to 8, and items 9 and 12-14 are empty, so files are
numbered sequentially by the questions that actually exist.

## Folder tasks (task2, task6)
ASGI projects (`daphne` + `channels`, in-memory channel layer, no Redis needed):
* `python run_demo.py` - drives the consumer via `WebsocketCommunicator` and asserts the behaviour
* `python manage.py test` - the same checks as unit tests
* Browser demo: `python manage.py runserver` then open http://127.0.0.1:8000/

## Notes
* Task 1 sends a flat message `{"type": "order.update", "id": ..., "status": ...}` (the question's
  "payload" is merged into the message, the usual Channels convention).
* Task 6: the original consumer's real defect was that an empty-string status was still broadcast;
  other hardening changes are listed in `task6app/consumers.py`.
