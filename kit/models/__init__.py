# SPDX-License-Identifier: GPL-3.0-or-later
"""The 3D model of every system MainUI knows: kit/models/systems/<id>.py, one module each.

A module builds `m = Model('<id>')` at module level (model.py has the helpers and
conventions) and may set:

    SUBJECT = "Sony PlayStation (SCPH-1001)"   what the model is
    REFS = ["File:...jpg"]  Wikimedia Commons photos the shape was taken from
    VIEW = (yaw, pitch)    the 3D icon's camera, degrees (yaw 30 = from the front right,
                           pitch 24 = looking down); default DEFAULT_VIEW
    FLAT = (yaw, pitch)    the flat (2D) icon's view, orthographic; default (0, 0), the front
    FOV = 30               the 3D icon's field of view in degrees

    load(sid) -> Model     ids() -> every id with a module     meta(sid) -> dict
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from model import IMAGE, ROLES, Mat, Model  # noqa: E402,F401

DEFAULT_VIEW = (30.0, 24.0)
DEFAULT_FLAT = (0.0, 0.0)
DEFAULT_FOV = 30.0
_mods = {}


def module(sid):
    mod = _mods.get(sid)
    if mod is None:
        path = HERE / "systems" / f"{sid}.py"
        name = "sysmodel_" + "".join(c if c.isalnum() else "_" for c in sid)
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
        _mods[sid] = mod
    return mod


def has(sid):
    return (HERE / "systems" / f"{sid}.py").exists()


def load(sid):
    return module(sid).m


def meta(sid):
    mod = module(sid)
    return {
        "subject": getattr(mod, "SUBJECT", sid),
        "view": tuple(getattr(mod, "VIEW", DEFAULT_VIEW)),
        "flat": tuple(getattr(mod, "FLAT", DEFAULT_FLAT)),
        "fov": float(getattr(mod, "FOV", DEFAULT_FOV)),
        "refs": list(getattr(mod, "REFS", [])),
    }


def ids():
    """Every system with a model (modules starting with _ are shared helpers)."""
    return sorted(p.stem for p in (HERE / "systems").glob("*.py") if not p.stem.startswith("_"))


def check(sid):
    """Problems with a model, as strings (none = fine)."""
    out = []
    m = load(sid)
    if not m.tris:
        return ["no triangles"]
    plain = sum(1 for t in m.tris if t[3] != IMAGE and getattr(t[3], "plain", False))
    if plain:
        out.append(f"{plain} triangles have a plain colour, not a Mat (no role)")
    if len(m.tris) > 2500:
        out.append(f"{len(m.tris)} triangles (2500 at most)")
    used = {i for t in m.tris for i in t[:3]}
    ys = [m.verts[i][1] for i in used]
    if min(ys) < -0.05:
        out.append(f"goes below y = 0 ({min(ys):.2f})")
    return out
