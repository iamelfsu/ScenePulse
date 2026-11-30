CREATE TABLE IF NOT EXISTS scenes (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    budget_mb INTEGER NOT NULL CHECK (budget_mb > 0)
);

CREATE TABLE IF NOT EXISTS assets (
    id SERIAL PRIMARY KEY,
    scene_id INTEGER NOT NULL REFERENCES scenes(id) ON DELETE CASCADE,
    name VARCHAR(120) NOT NULL,
    size_mb INTEGER NOT NULL CHECK (size_mb > 0),
    is_compressed BOOLEAN NOT NULL DEFAULT FALSE,
    specs JSONB NOT NULL DEFAULT '{}'::jsonb CHECK (jsonb_typeof(specs) = 'object'),
    UNIQUE (scene_id, name)
);

CREATE INDEX IF NOT EXISTS idx_assets_scene_id ON assets(scene_id);

-- Initial Seed Data
INSERT INTO scenes (name, budget_mb) VALUES
    ('Whispering_Woods', 1000),
    ('Blackrock_Dungeon', 1500),
    ('Stormhold_Castle', 2048),
    ('Arcane_Sanctum', 1200)
ON CONFLICT (name) DO NOTHING;

INSERT INTO assets (scene_id, name, size_mb, is_compressed, specs) VALUES
    (1, 'Ancient_Oak_Tree', 320, FALSE, '{"category": "Environment", "resolution": "4K", "poly_count": 45000}'),
    (1, 'Forest_Fog_VFX', 280, FALSE, '{"category": "Magic_VFX", "resolution": "2K", "particles": 12000}'),
    (1, 'Ambient_Wind_Audio', 150, TRUE, '{"category": "Audio", "resolution": "N/A", "format": "OGG"}'),
    (2, 'Shadow_Golem_Boss', 650, FALSE, '{"category": "Boss", "resolution": "4K", "animations": 24}'),
    (2, 'Torch_Fire_Shader', 300, FALSE, '{"category": "Magic_VFX", "resolution": "2K", "dynamic_light": true}'),
    (3, 'Royal_Keep_Mesh', 900, FALSE, '{"category": "Environment", "resolution": "4K", "poly_count": 120000}'),
    (3, 'Siege_Catapult', 550, FALSE, '{"category": "3D_Model", "resolution": "4K", "animations": 8}'),
    (3, 'Castle_Guards_Pack', 400, TRUE, '{"category": "3D_Model", "resolution": "2K", "animations": 15}'),
    (4, 'Astral_Portal_Core', 550, FALSE, '{"category": "Magic_VFX", "resolution": "4K", "particles": 30000}')
ON CONFLICT (scene_id, name) DO NOTHING;
