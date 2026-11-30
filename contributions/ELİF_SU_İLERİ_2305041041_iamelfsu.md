# Elif Su İleri 

## My part: `app.py` (with Hilal Onay), `test_logic.py` and the repository files

I worked on `app.py` together with Hilal Onay, wrote the offline unit tests in `test_logic.py`, and set up the repository files.

### `app.py` (together with Hilal Onay)
- Set up the CLI commands with `argparse` (`list`, `inspect`, `add-asset`, `compress`, `move-asset`, `delete-asset`, `search`, `export`).
- Worked on the `rich` terminal output and the `ALERT: VRAM GUARD` panel that offers 50% compression when a scene goes over budget.
- Tested the edge cases together, such as triggering the overflow alert, the JSONB search and rollbacks when an action is cancelled.

### `test_logic.py` (unit tests)
- **`TestSceneBudgetLogic` class**: tests the memory-budget rules from `models.py` without connecting to Supabase. Run with `python test_logic.py -v`.
- **`setUp()`**: creates a fresh test scene (1000 MB budget, 750 MB used) before every test, so the tests don't affect each other.
- **`test_memory_calculations`**: checks `used_mb`, `remaining_mb` and the `HEALTHY` status.
- **`test_budget_overflow_detection`**: checks that a 200 MB asset fits and a 400 MB asset overflows by exactly 150 MB.
- **`test_compression_reduction`**: checks that compression turns 400 MB into 200 MB, which then fits the budget (the same case as the VRAM Guard demo in the README).
- **`test_status_labels`**: adds assets one by one and checks the status change `HEALTHY` → `WARNING_NEAR_LIMIT` → `CRITICAL_OVERFLOW`.

### Repository files
- **`requirements.txt`**: lists `psycopg[binary]`, `rich` and `python-dotenv`, so everything installs with `pip install -r requirements.txt`.
- **`.gitignore`**: keeps `.env` (the database password), Python caches, virtual environments and the generated `memory_report.json` out of GitHub.
- **`README.md`**: explains what ScenePulse does, what each file is for, who did which part and how to run the project.

### Course topics used
`argparse`, `rich`, `unittest` (`TestCase`, `setUp()`, assertions), `pip` and `requirements.txt`, `.env` files, Git and `.gitignore`.
