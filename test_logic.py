import unittest
from models import Scene, Asset, SceneHealth

class TestSceneBudgetLogic(unittest.TestCase):
    def setUp(self):
        self.scene = Scene(
            id=1,
            name="Test_Forest",
            budget_mb=1000,
            assets=[
                Asset(id=1, scene_id=1, name="Trees", size_mb=500),
                Asset(id=2, scene_id=1, name="Rocks", size_mb=250),
            ],
        )

    def test_memory_calculations(self):

        self.assertEqual(self.scene.used_mb, 750)
        self.assertEqual(self.scene.remaining_mb, 250)
        self.assertEqual(self.scene.status, SceneHealth.HEALTHY)

    def test_budget_overflow_detection(self):

        self.assertLessEqual(self.scene.check_overflow(200), 0)
        self.assertEqual(self.scene.check_overflow(400), 150)

    def test_compression_reduction(self):
        dragon = Asset(id=3, scene_id=1, name="Red_Dragon", size_mb=400)
        compressed_mb = dragon.calculate_compressed_size()
        self.assertEqual(compressed_mb, 200)
        self.assertLessEqual(self.scene.check_overflow(compressed_mb), 0)

    def test_status_labels(self):

        self.assertEqual(self.scene.status, SceneHealth.HEALTHY)

        self.scene.assets.append(Asset(id=3, scene_id=1, name="Fog_VFX", size_mb=100))
        self.assertEqual(self.scene.status, SceneHealth.WARNING)

        self.scene.assets.append(Asset(id=4, scene_id=1, name="Giant_Boss", size_mb=200))
        self.assertEqual(self.scene.status, SceneHealth.CRITICAL)


if __name__ == "__main__":
    unittest.main()

