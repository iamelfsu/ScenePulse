# Sedanur Bayram — 2509051037 — @sedabayram

## My part: `models.py` (domain model and business rules)

I wrote `models.py`, the part of ScenePulse that holds the data classes and the memory-budget rules. It does not talk to the database, so the same rules are used by `app.py`, `repository.py` and `test_logic.py`.

### What I built
- **`SceneHealth` enum** (`str, Enum`): the three states of a scene — `HEALTHY`, `WARNING_NEAR_LIMIT`, `CRITICAL_OVERFLOW`. Because it also inherits from `str`, each state can be printed in the terminal and written to the JSON report directly.
- **`Asset` dataclass**: one game asset with its scene, name, size in MB, compression flag and a `specs` dictionary for flexible metadata (resolution, category). `field(default_factory=dict)` gives every asset its own dictionary.
- **`calculate_compressed_size()`**: returns half of the asset's size (at least 1 MB). `app.py` uses it for the 50% compression offered by the VRAM Guard alert.
- **`Scene` dataclass**: one game map with its memory budget and its list of assets.
- **`@property` memory calculators**: `used_mb`, `remaining_mb`, `usage_percent` and `status` are calculated from the assets every time they are read, so they are never out of date.
- **Status rule**: above 100% of the budget is `CRITICAL`, 80% or more is `WARNING`, anything lower is `HEALTHY`.
- **`check_overflow(new_size_mb)`**: tells how many MB a new asset would go over the budget. A positive result means overflow; `app.py` uses it before adding or moving an asset.
- **`SceneStore` Protocol**: the list of methods a data store must have (`get_all_scenes`, `add_asset`, `move_asset`, `search_assets`, ...). The commands in `app.py` depend on this interface instead of a concrete class (dependency injection); `repository.py` provides the real PostgreSQL implementation.

### Course topics used
Dataclasses, `Enum`, type hints, `@property`, `typing.Protocol`, list comprehensions with `sum()`.