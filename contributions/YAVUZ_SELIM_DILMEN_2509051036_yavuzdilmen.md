# Yavuz Selim Dilmen — 2509051036 — @yavuzdilmen

## My part: `test_logic.py` (unit tests) and repository configuration

I wrote `test_logic.py`, the offline test suite of ScenePulse, and set up the repository files (`requirements.txt`, `.gitignore`, `README.md`). The tests import only `models.py`, so they check the memory-budget rules without connecting to Supabase.

### What I built
- **`TestSceneBudgetLogic` class** (`unittest.TestCase`): groups all budget tests. Running `python test_logic.py -v` executes them and shows each result in the terminal.
- **`setUp()` fixture**: creates a fresh `Test_Forest` scene (1000 MB budget, 750 MB used) before every test, so a test that adds assets does not affect the others.
- **`test_memory_calculations`**: checks that `used_mb` is 750, `remaining_mb` is 250 and the status is `HEALTHY`.
- **`test_budget_overflow_detection`**: checks that a 200 MB asset fits and a 400 MB asset gives exactly +150 MB overflow from `check_overflow()`.
- **`test_compression_reduction`**: checks that `calculate_compressed_size()` turns a 400 MB asset into 200 MB, which then fits the budget. This is the same scenario as the VRAM Guard demo in the README (`Red_Dragon_Boss`).
- **`test_status_labels`**: adds assets step by step and checks the status change `HEALTHY` → `WARNING_NEAR_LIMIT` → `CRITICAL_OVERFLOW`.
- **`requirements.txt`**: lists `psycopg[binary]`, `rich` and `python-dotenv` with minimum versions, so the project installs with one `pip install -r requirements.txt`.
- **`.gitignore`**: keeps `.env` (database password), Python caches, virtual environments, editor files and the generated `memory_report.json` out of the repository.
- **`README.md`**: explains what ScenePulse does, what each file is for, who did which part and how to run the project step by step.

### Course topics used
`unittest`, `TestCase` and `setUp()`, assertions (`assertEqual`, `assertLessEqual`), dependency management with `pip`, environment variables with `.env`, Git and `.gitignore`.
