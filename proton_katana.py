"""Runtime defaults shipped only with the Katana 15 build."""

import os
from pathlib import Path


def apply(env, compat_config):
    if env.get("PROTON_KATANA", "1") == "0" or "wined3d" in compat_config:
        return

    # Six P-cores and four E-cores. Reduce concurrent pipeline compilation
    # during gameplay without restricting the game's own threads or affinity.
    # DXVK reads inline settings last, so leave a user's config file alone.
    if not any(key in env for key in ("DXVK_CONFIG", "DXVK_CONFIG_FILE", "WINE_CPU_TOPOLOGY")):
        try:
            game_dir = Path(env.get("STEAM_COMPAT_INSTALL_PATH") or ".")
            if (len(os.sched_getaffinity(0)) == 16 and not Path("dxvk.conf").exists()
                    and not (game_dir / "dxvk.conf").exists()):
                env["DXVK_CONFIG"] = "dxvk.numCompilerThreads = 10"
        except OSError:
            pass

    # Steam usually provides its own NVIDIA cache. Only supply a fallback
    # inside its per-game shader directory. Never resize the shared GL cache.
    root = env.get("STEAM_COMPAT_SHADER_PATH", "")
    if (not os.path.isabs(root) or "__GL_SHADER_DISK_CACHE_PATH" in env
            or env.get("__GL_SHADER_DISK_CACHE") == "0"
            or env.get("PROTON_LOCAL_SHADER_CACHE") == "0"):
        return

    cache = Path(root) / "nvidiav1"
    try:
        cache.mkdir(exist_ok=True)
    except OSError:
        return
    if os.access(cache, os.W_OK | os.X_OK):
        env["__GL_SHADER_DISK_CACHE_PATH"] = str(cache)
        env.setdefault("__GL_SHADER_DISK_CACHE_SIZE", str(4 * 1024**3))
