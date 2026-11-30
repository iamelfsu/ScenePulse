# What Does ScenePulse Do?

- When a modern 3D game is being developed, a massive amount of heavy visual and audio assets is continuously added into different game maps by level designers. If these memory footprints are not carefully audited against each scene's hardware VRAM limit, discovering critical memory bottlenecks and preventing fatal out-of-memory crashes becomes nearly impossible. Tracking asset sizes and technical specifications manually across multiple scenes and spreadsheets is highly inefficient and impractical.

- This is exactly where our **ScenePulse** project comes into play. Designed as a cloud-backed, relational developer CLI tool powered by **PostgreSQL (Supabase)**, it connects game maps (`scenes`) and 3D assets (`assets`) via strict relational constraints while automatically storing flexible technical metadata (such as resolutions, categories, and polygon counts) inside native `JSONB` columns.

- Moreover, beyond simply storing asset records, the program performs intelligent **VRAM Guard** budget verification in the background by dynamically tracking scene memory consumption. If a developer attempts to add or transfer an asset that pushes a scene over its maximum megabyte limit, ScenePulse immediately halts the database transaction, flags it as a critical overflow anomaly, and triggers an interactive **`ALERT: VRAM GUARD`** warning offering 50% texture compression before saving.

- In addition to proactive overflow protection, the engine executes full `ACID`-compliant database mutations (`INNER JOIN` inspections, `jsonb_set` updates, and cross-scene transfers) and filters heavy assets via dynamic multi-parameter `JSONB` queries (`--res`, `--category`, `--min-mb`) to deliver a comprehensive memory audit report (`memory_report.json`) without requiring manual human oversight.

---

## Repository Directory Map & Script Architecture

### The Root Directory Files
*   **`app.py`**: This is the primary system application and main CLI automation entry point. It captures terminal subcommands (`list`, `inspect`, `add-asset`, `compress`, `move-asset`, `delete-asset`, `search`, `export`) natively via `argparse`, validates user inputs, renders color-coded `rich` terminal tables and `ALERT` panels, and exports the structured `memory_report.json`.
*   **`models.py`**: This serves as our pure domain and business-rule engine. It defines the `@dataclass` entities (`Scene`, `Asset`), the `SceneHealth` enum, `@property` memory calculators (`used_mb`, `remaining_mb`, `usage_percent`), overflow detection rules (`check_overflow`), and the `SceneStore` `Protocol` interface for clean Dependency Injection.
*   **`repository.py`**: This acts as our dedicated PostgreSQL Data Access Layer (Repository Pattern). It executes all SQL operations via `psycopg`, performs `INNER JOIN` relational queries, runs dynamic `JSONB` filters and `jsonb_set` updates, and wraps every write operation inside atomic `with conn.transaction():` boundaries with automatic `ROLLBACK` protection.
*   **`test_logic.py`**: This serves as our standalone `unittest` verification laboratory. It constructs in-memory scenes and assets without connecting to the live Supabase server, allowing instant offline verification of our core budget, compression, and health status logic.
*   **`schema.sql`**: Contains the complete PostgreSQL DDL and seed script (`CREATE TABLE`, `FOREIGN KEY`, `CHECK`, `UNIQUE`, `INDEX`, and initial game map records) required to initialize the relational and `JSONB` database structure.
*   **`requirements.txt`**: Lists the exact Python dependencies (`psycopg[binary]`, `rich`, `python-dotenv`) needed to run the application smoothly.
*   **`.env.example`**: Provides a safe, credential-free template showing the required `DATABASE_URL` format for connecting to Supabase PostgreSQL.
*   **`.gitignore`**: A Git configuration layer that programmatically marks sensitive credentials (`.env`), Python cache folders (`__pycache__/`), and generated runtime outputs (`memory_report.json`) as untracked so they never clutter or compromise our public repository.
*   **`README.md`**: This current documentation guide, providing a technical breakdown of the system and mapping our real-world automated business rules directly to our weekly lecture topics.

### The `contributions/` Folder (Group Mandate Compliance)
As required by the official portfolio guidelines, this dedicated folder contains individual Markdown (`.md`) documentation logs tracking the team's distributed tasks:
*   **`YAVUZ_SELİM_DİLMEN_2509051036_yavuzdilmen.md`**: Designed the PostgreSQL relational & `JSONB` schema (`schema.sql`), developed `repository.py` with `INNER JOIN` queries and atomic transactions, and integrated dynamic `JSONB` search.
*   **`HİLAL_ONAY_2609011056_nyx78.md`**: Worked on developing the `argparse` CLI and `rich` terminal UI (`app.py`), implemented interactive `ALERT: VRAM GUARD` prompts, input validation guards, and the JSON report `export` feature.
*   **`SEDANUR_BAYRAM_2509051037_sedabayram.md`**: Developed `models.py` by defining `Scene` and `Asset` dataclasses, `SceneHealth` enum, `@property` memory calculators, overflow business rules, and the `SceneStore` `Protocol`.-
*   **`ELİF_SU_İLERİ_2305041041_iamelfsu.md`**: *   **`ELİF_SU_İLERİ_2305041041_iamelfsu.md`**: Co-developed the CLI workflows in `app.py`, built the database-free `unittest` suite (`test_logic.py`), verified overflow and compression edge cases, and structured repository configuration files (`.gitignore`, `requirements.txt`, `README.md`).


---

## Step-by-Step Execution Workflow (How to Test & Run)

To evaluate the core automation metrics and database persistence of **ScenePulse**, follow these sequential terminal execution steps in your command-line environment (VS Code Terminal / Bash):

### Step 1: Verify Core Business Logic Offline (Unit Testing)
Before connecting to the cloud database, execute the standalone unit test module to verify all budget and compression calculations in memory:
```bash
python test_logic.py -v
```
*   **System Action:** This triggers our database-decoupled `unittest` suite. It constructs an in-memory scene and verifies `used_mb`, `remaining_mb`, `check_overflow`, 50% compression reduction, and `SceneHealth` transitions without network dependency.

### Step 2: Inspect Live Scenes & Trigger the VRAM Guard Alert (CLI & PostgreSQL)
Once offline tests pass, execute our primary Command-Line Interface (CLI) engine to inspect live Supabase records and test the overflow alert rule:
```bash
python app.py list
python app.py add-asset --scene 1 --name "Red_Dragon_Boss" --mb 400 --category Boss --res 4K
```
*   **System Action:** Our `argparse` mechanism intercepts the flags natively from the terminal boundary. `list` renders live scene memory bars from PostgreSQL, while `add-asset` detects a `+150 MB` budget overflow, triggers the red **`ALERT: VRAM GUARD`** prompt, and commits the compressed `200 MB` asset inside an `ACID` transaction upon confirmation (`y`). Re-running `python app.py inspect --scene 1` after restarting the terminal confirms persistent cloud storage.

### Optional: Search, Compress, Transfer & Export Audit Report
If you want to filter assets via dynamic `JSONB` queries, optimize existing assets, or generate a full JSON audit report:
```bash
python app.py search --category Boss --res 4K --min-mb 300
python app.py compress --asset 4
python app.py move-asset --asset 2 --to-scene 4
python app.py export --out memory_report.json
```
