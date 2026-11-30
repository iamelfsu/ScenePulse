import os
from typing import Any
import psycopg 
from psycopg.types.json import Jsonb
from dotenv import load_dotenv
from models import Scene, Asset 

load_dotenv()

class SceneRepository:
    def __init__(self, db_url: str | None = None):
        self.db_url = db_url or os.getenv("DATABASE_URL")
        if not self.db_url:
            raise ValueError("DATABASE_URL is not set in the environment variables. Please check your .env file.")

    def _connect(self):
        return psycopg.connect(self.db_url, connect_timeout=10)

    def get_all_scenes(self) -> list[Scene]:
        with self._connect() as conn:
            scenes_rows = conn.execute(
                "SELECT id, name, budget_mb FROM scenes ORDER BY id"
            ).fetchall()

            scenes_map = {
                row[0]: Scene(id = row[0], name=row[1], budget_mb=row[2])
                for row in scenes_rows
            }

            assets_rows = conn.execute(
                """
                SELECT id, scene_id, name, size_mb, is_compressed, specs FROM assets ORDER BY id
                """
            ).fetchall()

            for row in assets_rows:
                asset = Asset(
                    id=row[0],
                    scene_id=row[1],
                    name=row[2],
                    size_mb=row[3],
                    is_compressed=row[4],
                    specs=row[5] or {},
                )
                if asset.scene_id in scenes_map:
                    scenes_map[asset.scene_id].assets.append(asset)

            return list(scenes_map.values())

    def get_scene_by_id(self, scene_id: int) -> Scene | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT id, name, budget_mb FROM scenes WHERE id = %s",
                (scene_id,),
            ).fetchone()

            if row is None:
                return None

            scene = Scene(
                id=row[0],
                name=row[1],
                budget_mb=row[2]
            )

            asset_rows = conn.execute(
                """
                SELECT a.id, a.scene_id, a.name, a.size_mb, a.is_compressed, a.specs FROM assets AS a 
                INNER JOIN scenes AS s ON s.id = a.scene_id 
                WHERE s.id = %s 
                ORDER BY a.id
                """,
                (scene_id,),
            ).fetchall()

            for a_row in asset_rows:
                scene.assets.append(
                    Asset(
                        id=a_row[0],
                        scene_id=a_row[1],
                        name=a_row[2],
                        size_mb=a_row[3],
                        is_compressed=a_row[4],
                        specs=a_row[5] or {},
                    )
                )

            return scene

    def get_asset_by_id(self, asset_id: int) -> Asset | None:

        with self._connect() as conn: 
            row = conn.execute(
                """
                SELECT id, scene_id, name, size_mb, is_compressed, specs
                FROM assets WHERE id = %s
                """,
                (asset_id,),
            ).fetchone()

            if row is None:
                return None

            return Asset(
                id=row[0],
                scene_id=row[1],
                name=row[2],
                size_mb=row[3],
                is_compressed=row[4],
                specs=row[5] or {},
            )


    def add_asset(self, asset: Asset) -> int:
        with self._connect() as conn:
            with conn.transaction():
                cur = conn.execute(
                    """
                    INSERT INTO assets (scene_id, name, size_mb, is_compressed, specs)
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING id
                    """,
                    (
                        asset.scene_id,
                        asset.name,
                        asset.size_mb,
                        asset.is_compressed,
                        Jsonb(asset.specs),
                    ),
                )

                new_id = cur.fetchone()[0]
                return new_id

    def compress_asset(self, asset_id: int, new_size_mb: int) -> bool:
        with self._connect() as conn:
            with conn.transaction():
                cur = conn.execute(
                    """
                    UPDATE assets
                    SET size_mb = %s, is_compressed = TRUE,
                    specs = jsonb_set(specs, '{compressed}', 'true'::jsonb)
                    WHERE id = %s AND is_compressed = FALSE
                    """,
                    (new_size_mb, asset_id),
                )
                return cur.rowcount > 0

    def move_asset(self, asset_id: int, target_scene_id: int) -> bool:
        with self._connect() as conn:
            with conn.transaction():
                cur = conn.execute(
                    "UPDATE assets SET scene_id = %s WHERE id = %s",
                    (target_scene_id, asset_id),
                )
                return cur.rowcount > 0

    def delete_asset(self, asset_id: int) -> bool:
        with self._connect() as conn:
            with conn.transaction():
                cur = conn.execute(
                    "DELETE FROM assets WHERE id = %s",
                    (asset_id,)
                )
                return cur.rowcount > 0

    def search_assets(self, resolution: str | None = None, category: str | None = None, min_mb: int | None = None,) -> list[tuple[Asset, str]]:

        conditions: list[str] = []
        params: list[Any] = []

        if resolution:
            conditions.append("a.specs ->> 'resolution' ILIKE %s")
            params.append(resolution)
        if category:
            conditions.append("a.specs ->> 'category' ILIKE %s")
            params.append(category)
        if min_mb is not None:
            conditions.append("a.size_mb >= %s")
            params.append(min_mb)

        where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

        query = f"""
        SELECT a.id, a.scene_id, a.name, a.size_mb, a.is_compressed, a.specs, s.name
            FROM assets AS a
            INNER JOIN scenes AS s ON s.id = a.scene_id
            {where_clause}
            ORDER BY a.size_mb DESC
        """

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()

            results = []
            for r in rows:
                asset = Asset(
                    id=r[0],
                    scene_id=r[1],
                    name=r[2],
                    size_mb=r[3],
                    is_compressed=r[4],
                    specs=r[5] or {},
                )
                results.append((asset, r[6]))
            return results