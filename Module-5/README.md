# Module 5 - Custom exception handling in Django

Setup (once):  `pip install -r requirements.txt`   (Python 3.10+)

Run everything:  `python run_all.py`

| Doc # | Topic | How to run |
|---|---|---|
| 1 | `fetch_user_data` (API exceptions -> dicts) | `python task1.py` |
| 2 | Order view bug-fix (404 / 400 / 500) | `python task2.py` |
| 3 | `InvalidRequestError` + standard error response | `python task3.py` |
| 4 | User -> Profile -> Settings with `ObjectDoesNotExist` | `cd task4 && python run_demo.py` |
| 5 | Multi-stage view, 404/400 routing, rollback | `cd task5 && python run_demo.py` |
| 6 | `handle_order_request` (400/402/404/500) | `python task6.py` |
| 7 | MCQ - answer **B** | `python task7.py` |
| 8 | MCQ - answer **C** | `python task8.py` |
| 9 | Product discount view (404/400/503/500) | `cd task9 && python run_demo.py` |
| 10 | MCQ - answer **D** | `python task10.py` |
| 11 | MCQ - answer **D** | `python task11.py` |
| 12 | MCQ - answer **B** | `python task12.py` |
| 13 | Fix `get_user_view` | `cd task13 && python run_demo.py` |
| 14 | Fix `process_user_view` | `cd task14 && python run_demo.py` |

Numbering follows the order of questions in the document.

## Folder tasks (task4, task5, task9, task13, task14)
Each is a small Django project: `config/` (settings, urls), `taskNapp/` (models, views, urls, tests, seed).
* `python run_demo.py` - zero-setup demo (in-memory DB, prints every scenario, asserts results)
* `python manage.py test` - unit tests
* Live server: `python manage.py migrate --run-syncdb && python manage.py seed_taskN && python manage.py runserver`
  (task14: run `seed_task14` only once on a fresh DB)

## Notes
* Tasks 2, 4, 5, 9, 13 and 14 ask you to "find and fix bugs" in code that is NOT included in the
  .docx (only task 9, 13 and 14's code is partly shown). Where the original was missing, the buggy
  version is reconstructed in the docstring; the working fix is in the code.
* Task 10's option D is cut off in the source document; the explanation follows the keyed answer.
