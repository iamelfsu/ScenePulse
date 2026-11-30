from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Protocol

class SceneHealth(str, Enum):
    HEALTHY = "HEALTHY"
    WARNING = "WARNING_NEAR_LIMIT"
    CRITICAL = "CRITICAL_OVERFLOW"

@dataclass
class Asset:
    id: int | None
    scene_id: int 
    name: str
    size_mb: int
    is_compressed: bool = False
    specs: dict[str, Any] = field(default_factory=dict)

    def calculate_compressed_size(self) -> int:
        return max(1, self.size_mb // 2)

@dataclass
class Scene:
    id: int
    name: str
    budget_mb: int
    assets: list[Asset] = field(default_factory=list)

    @property
    def used_mb(self) -> int:
        return sum(asset.size_mb for asset in self.assets)

    @property
    def remaining_mb(self) -> int:
        return self.budget_mb - self.used_mb

    @property
    def usage_percent(self) -> float:
        return(self.used_mb / self.budget_mb) * 100

    @property
    def status(self) -> SceneHealth:
        if self.usage_percent > 100:
            return SceneHealth.CRITICAL
        elif self.usage_percent >= 80:
            return SceneHealth.WARNING
        return SceneHealth.HEALTHY

    def check_overflow(self, new_size_mb: int) -> int:
        return (self.used_mb + new_size_mb) - self.budget_mb

class SceneStore(Protocol):
    #Dependency Injection için Yapısal Arayüz (Protocol)
    def get_all_scenes(self) -> list[Scene]: ...
    def get_scene_by_id(self, scene_id: int) -> Scene | None: ...
    def get_asset_by_id(self, asset_id: int) -> Asset | None: ...
    def add_asset(self, asset: Asset) -> int: ...
    def compress_asset(self, asset_id: int, new_size_mb: int) -> bool: ...
    def move_asset(self, asset_id: int, target_scene_id: int) -> bool: ...
    def delete_asset(self, asset_id: int) -> bool: ...
    def search_assets(
        self,
        resolution: str | None = None,
        category: str | None = None,
        min_mb: int | None = None,
    ) -> list[tuple[Asset, str]]: ...

    
    