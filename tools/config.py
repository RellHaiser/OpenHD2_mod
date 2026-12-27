"""config.py : where the scripts of the guns find things. The unpacked game (its Models and Maps) is expected in `unpacked` beside the repository's folders; every path can be given in the environment."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
TOOLS_DIR = PIPELINE_DIR = HD2_FORMATS_DIR = ROOT
UNPACKED_DIR = Path(os.environ.get("HD2_UNPACKED", REPO / "unpacked"))
UNPACKED_MODELS_DIR = Path(os.environ.get("HD2_MODELS_DIR", UNPACKED_DIR / "Models"))
UNPACKED_MAPS_DIR = Path(os.environ.get("HD2_MAPS_DIR", UNPACKED_DIR / "Maps"))
BUILD_PACK_DIR = Path(os.environ.get("HD2_BUILD", REPO / "build" / "pack"))                    # finished files go here; copy them into the mod's folder from there
PYTHON_EXE = Path(os.environ.get("HD2_PYTHON", sys.executable))
BLENDER_EXE = Path(os.environ.get("BLENDER", "blender"))
SCULTA_EXE = Path(os.environ.get("SCULTA_EXE", "sculta"))
FPV_VERT_LIMIT = 30000                                                                       # a first-person model above this is refused

for _k, _v in (("HD2_MODELS_DIR", UNPACKED_MODELS_DIR), ("HD2_MAPS_DIR", UNPACKED_MAPS_DIR), ("SCULTA_EXE", SCULTA_EXE)):
    os.environ.setdefault(_k, str(_v))
for _p in ("Models", "Maps"):
    (BUILD_PACK_DIR / _p).mkdir(parents=True, exist_ok=True)


def setup_sys_path() -> None:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
