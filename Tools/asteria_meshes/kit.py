"""Mesh kit for level 9, Asteria, the City of Hidden Stars, on Arche (Tools/asteria/README.md is the contract).

Asteria is on Arche, so its generators (Tools/asteria_meshes/*.py) build on Arche's kit (which builds on the Grove's,
over the Conclave's toolkit), as Hesper's do. Import everything from here:

    from kit import *      # Part, the toolkit primitives, fl, np, math, the slots, Arche's palette and Asteria's

Conventions are Arche's: metres; x forward (a mesh with a front faces +x), y right, z up; faces wound counter-clockwise
seen from outside; what stands on the ground has its lowest point at z 0 and its footprint centred on the origin; what
hovers is centred on the origin. Vertex colour is the albedo (linear RGB, at most 0.9; glow slots carry the light's
colour) and the slot decides the surface. Every declared slot must be used by a face.

The slots are Arche's (Content/Python/physis_asteria_tools.py maps each to Asteria's night grading of Arche's look).

The look (author, 2026-11-19): realistic, night. Moonlight and starlight; the city's own lights carry the scene. Four
lights: the Serene's lamps ice blue (most of them dark until the Shroud lifts), the Umbra (the Shroud's forced dark)
violet in black, the AL's red, and Sit With's ember rose, the one warm light.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_ARCHE = str(ROOT / 'Tools/arche_meshes')
import importlib.util as _util  # noqa: E402

_spec = _util.spec_from_file_location('physis_arche_kit', ROOT / 'Tools/arche_meshes/kit.py')
_arche = _util.module_from_spec(_spec)
_spec.loader.exec_module(_arche)
globals().update({k: v for k, v in vars(_arche).items() if not k.startswith('_') and k not in ('HERE', 'ROOT')})
# Arche's kit put its own folder first on the path: Asteria's goes in front of it so `import land` finds Asteria's.
for _path in (_ARCHE, str(HERE)):
    while _path in sys.path:
        sys.path.remove(_path)
sys.path.insert(0, str(HERE))

col = _arche.col
WOOD = 'CN_Bark'                        # dark wood: the reading room's table and shelves

# ---------------------------------------------------------------- Asteria's palette (linear RGB)
STONE_MOON = col(.560, .570, .600)      # the First Ones' pale stone: the reference colour of the STONE slot
STONE_SHADOW = col(.300, .310, .340)
ROCK_NIGHT = col(.110, .110, .130)      # the crater's dark basalt: the reference colour of the ROCK slot
ROCK_BLUE = col(.070, .075, .095)
DUST_NIGHT = col(.300, .300, .320)
SILVER = col(.550, .560, .580)          # the Orrery's metal
SILVER_DARK = col(.150, .155, .170)
ELECTRUM_N = col(.600, .520, .300)
MOSS_NIGHT = col(.120, .150, .130)
PEARL = col(.620, .620, .640)
INDIGO = col(.060, .060, .160)
VIOLET = col(.200, .100, .320)
UMBRA = col(.025, .018, .045)           # the Shroud's dark
PARCHMENT = col(.560, .500, .380)
WOOD_DARK = col(.120, .080, .055)
GLASS_N = col(.300, .360, .420)
# Lights (GLOW slot): the Serene's lamps, the Umbra's sparks, Sit With, starlight.
GLOW_LAMP = col(.550, .850, 1.0)
GLOW_UMBRA = col(.620, .300, 1.0)
GLOW_EMBER = col(1.0, .430, .330)
GLOW_STAR = col(.900, .930, 1.0)
