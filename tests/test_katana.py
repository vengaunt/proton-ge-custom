import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import proton_katana


class KatanaProfileTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(directory.name)
        self.root = Path(directory.name)
        self.env = {"STEAM_COMPAT_SHADER_PATH": directory.name}
        affinity = patch("os.sched_getaffinity", return_value=set(range(16)))
        self.affinity = affinity.start()
        self.addCleanup(affinity.stop)

    def test_defaults_are_idempotent(self):
        proton_katana.apply(self.env, set())
        cache = self.root / "nvidiav1"
        self.assertTrue(cache.is_dir())
        self.assertEqual(self.env["__GL_SHADER_DISK_CACHE_PATH"], str(cache))
        self.assertEqual(self.env["__GL_SHADER_DISK_CACHE_SIZE"], str(4 * 1024**3))
        self.assertEqual(self.env["DXVK_CONFIG"], "dxvk.numCompilerThreads = 10")
        previous = self.env.copy()
        proton_katana.apply(self.env, set())
        self.assertEqual(self.env, previous)

    def test_existing_settings_win(self):
        self.env.update(DXVK_CONFIG="dxvk.numCompilerThreads = 0",
                        __GL_SHADER_DISK_CACHE_PATH="/custom",
                        VKD3D_SHADER_CACHE_PATH="0", PROTON_NO_NTSYNC="1")
        previous = self.env.copy()
        proton_katana.apply(self.env, set())
        self.assertEqual(self.env, previous)
        self.assertFalse((self.root / "nvidiav1").exists())

    def test_user_limits_and_config_files(self):
        for key in ("DXVK_CONFIG_FILE", "WINE_CPU_TOPOLOGY"):
            env = {key: "custom"}
            proton_katana.apply(env, set())
            self.assertNotIn("DXVK_CONFIG", env)
        game = self.root / "Game Folder"
        game.mkdir()
        (game / "dxvk.conf").touch()
        env = {"STEAM_COMPAT_INSTALL_PATH": str(game)}
        proton_katana.apply(env, set())
        self.assertNotIn("DXVK_CONFIG", env)
        Path("dxvk.conf").touch()
        proton_katana.apply(self.env, set())
        self.assertNotIn("DXVK_CONFIG", self.env)

    def test_restricted_cpu_set(self):
        self.affinity.return_value = set(range(6))
        proton_katana.apply(self.env, set())
        self.assertNotIn("DXVK_CONFIG", self.env)

    def test_opt_out_and_wined3d(self):
        for env, config in [(dict(self.env, PROTON_KATANA="0"), set()), (self.env, {"wined3d"})]:
            previous = env.copy()
            proton_katana.apply(env, config)
            self.assertEqual(env, previous)
        self.assertFalse((self.root / "nvidiav1").exists())

    def test_cache_fallback_is_optional(self):
        for env in ({}, {"STEAM_COMPAT_SHADER_PATH": "relative"},
                    dict(self.env, __GL_SHADER_DISK_CACHE="0"),
                    dict(self.env, PROTON_LOCAL_SHADER_CACHE="0")):
            proton_katana.apply(env, set())
            self.assertNotIn("__GL_SHADER_DISK_CACHE_PATH", env)
        self.assertFalse((self.root / "nvidiav1").exists())
        (self.root / "nvidiav1").touch()
        proton_katana.apply(self.env, set())
        self.assertNotIn("__GL_SHADER_DISK_CACHE_PATH", self.env)
        self.assertNotIn("__GL_SHADER_DISK_CACHE_SIZE", self.env)
