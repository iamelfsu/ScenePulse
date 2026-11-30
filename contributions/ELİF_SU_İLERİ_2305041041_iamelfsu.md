# Elif Su İleri — 2305041041 — @iamelfsu

## My part: `schema.sql`, `repository.py` and helping with `app.py`

I designed the PostgreSQL database of ScenePulse and wrote `repository.py`, the file that talks to Supabase. I also worked on `app.py` together with Hilal Onay.

### `schema.sql` (database design)
- **`scenes` table**: each game map with a unique name and a memory budget (`CHECK budget_mb > 0`).
- **`assets` table**: each asset is linked to a scene with a `FOREIGN KEY` (`ON DELETE CASCADE`).
- **`specs JSONB` column**: stores flexible metadata like category and resolution.
- **`UNIQUE (scene_id, name)`**: the same asset name can't be added twice to one scene.
- **Seed data**: 4 scenes and 9 assets so the project can be tested right away.

### `repository.py` (database access)
- **`SceneRepository` class**: connects to Supabase using `DATABASE_URL` from `.env` and follows the `SceneStore` Protocol from `models.py`.
- **Reading data**: loads scenes and assets, using an `INNER JOIN` for a single scene.
- **Writing data**: add, compress, move and delete run inside `with conn.transaction():`, so if something fails everything is rolled back.
- **Compression**: updates the size and adds `"compressed": true` to the specs with `jsonb_set`.
- **JSONB search**: filters assets by `--res`, `--category` and `--min-mb`, using only the filters the user gives. Values are passed as parameters to prevent SQL injection.

### `app.py` (together with Hilal Onay)
- Set up the CLI commands with `argparse` (`list`, `inspect`, `add-asset`, `compress`, `move-asset`, `delete-asset`, `search`, `export`).
- Worked on the `rich` terminal output and the `ALERT: VRAM GUARD` panel that offers 50% compression when a scene goes over budget.
- Tested the edge cases together, such as triggering the overflow alert, the JSONB search and rollbacks when an action is cancelled.

### Course topics used
SQL tables and constraints, foreign keys, `JSONB`, `INNER JOIN`, transactions (`COMMIT`/`ROLLBACK`), `psycopg`, the Repository pattern, `typing.Protocol`, `.env` files, `argparse`, `rich`.
