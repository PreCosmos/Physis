"""Mesh kit for level 13, Fallow, the City Given Back (Tools/fallow/README.md is the contract).

Fallow's generators (Tools/fallow_meshes/*.py) build on Arche's kit (which builds on the Grove's, over the Conclave's
toolkit), as Ardent's and Aithra's do: the same slots and helpers, Fallow's own palette. Import everything from here:

    from kit import *      # Part, the toolkit primitives, fl, np, math, the slots, Arche's palette and Fallow's

Conventions are Arche's: metres; x forward (a mesh with a front faces +x), y right, z up; faces wound counter-clockwise
seen from outside; what stands on the ground has its lowest point at z 0 and its footprint centred on the origin; what
hovers is centred on the origin. Vertex colour is the albedo (linear RGB, at most 0.9; glow slots carry the light's
colour) and the slot decides the surface. Every declared slot must be used by a face.

Slots at Fallow (Content/Python/physis_fallow_tools.py maps each to its look):
  ENAMEL 'CN_Lacquer'  old paint (the Just's grey-green, tram cream and red, car colours): vertex colour is the paint
  ALLOY 'CN_Metal'     weathered steel: frames, rails, the Mast          ELECTRUM 'CN_Gold'  brass and bronze fittings
  STONE 'CN_White'     weathered concrete and dressed civic stone        ROCK 'CN_Black'     asphalt, tar roofs, rubber
  TILE 'CN_Blue'       glazed tile (the Lido, shop fronts)               RED 'CN_Red'        rust
  CLOTH 'CN_Cloth'     foliage as solid clusters (ivy, blossom, moss cushions, meadow flowers), awnings
  WOOD 'CN_Bark'       timber and bark                                   PLASTER 'CN_Plaster'  brick and render
  GLOW 'CN_Glow'       light (the GLOW_* colours)                        CRYSTAL 'CN_Glass'  window glass
  GROUND 'CN_Ground'   terrain only (layer weights)                      WATER 'CN_Water'    standing and running water

The look (author, 2026-11-23): an overgrown ruin in bright spring. Eleven springs of growth over a cleared capital:
concrete stained and mossed, steel rusted, paint peeling, glass gone; ivy, blossom and meadow over all of it. Lights:
the Order's amber, the Cipher's signal red, the camp's warm lanterns, Trace Reading's silver.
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
# Arche's kit put its own folder first on the path: Fallow's goes in front of it so `import land` finds ours.
for _path in (_ARCHE, str(HERE)):
    while _path in sys.path:
        sys.path.remove(_path)
sys.path.insert(0, str(HERE))
# Content/Python holds the plan (physis_fallow_plan).
_PY = str(ROOT / 'Content/Python')
if _PY not in sys.path:
    sys.path.append(_PY)

col = _arche.col
WOOD = 'CN_Bark'
PLASTER = 'CN_Plaster'
CORRUGATED = RED

# ---------------------------------------------------------------- Fallow's palette (linear RGB)
CONCRETE = col(.400, .390, .360)        # weathered concrete: the reference colour of the STONE slot
CONCRETE_PALE = col(.540, .530, .490)
CONCRETE_DARK = col(.180, .180, .165)
CONCRETE_MOSS = col(.210, .260, .140)   # concrete gone green where water runs
CIVIC = col(.560, .530, .460)           # the Assembly's dressed limestone
CIVIC_DARK = col(.300, .280, .240)
ASPHALT = col(.060, .060, .064)         # the reference colour of the ROCK slot
TAR = col(.040, .040, .042)
BRICK = col(.330, .130, .085)           # the reference colour of the PLASTER slot
BRICK_DARK = col(.190, .080, .055)
BRICK_PALE = col(.460, .250, .170)
RENDER = col(.560, .520, .440)
RENDER_PALE = col(.660, .630, .560)
PAINT_GREEN = col(.200, .260, .200)     # the Just's grey-green: the reference colour of the ENAMEL slot
PAINT_GREEN_PALE = col(.330, .390, .320)
PAINT_CREAM = col(.640, .590, .440)     # the trams
PAINT_TRAM = col(.400, .070, .050)
PAINT_WHITE = col(.660, .650, .610)
PAINT_BLUE = col(.090, .180, .330)
PAINT_OCHRE = col(.560, .400, .120)
PAINT_RED = PAINT_TRAM
PAINT_TEAL = col(.100, .280, .260)
STRIPE_AMBER = col(.720, .430, .060)    # the Just's markings
HAZARD_BLACK = col(.030, .030, .030)
STEEL = col(.330, .320, .300)           # weathered steel: the reference colour of the ALLOY slot
STEEL_DARK = col(.110, .105, .100)
STEEL_PALE = col(.480, .480, .460)
RUST = col(.300, .120, .050)            # the reference colour of the RED slot
RUST_PALE = col(.450, .230, .110)
RUST_DARK = col(.130, .055, .030)
BRASS = col(.620, .460, .200)
BRONZE = col(.180, .300, .240)          # verdigris (the statue, the clock)
TIMBER = col(.260, .200, .140)
TIMBER_DARK = col(.110, .085, .060)
GLASS = col(.160, .200, .200)
GLASS_PALE = col(.420, .520, .500)
RUBBER = col(.035, .035, .035)
TILE_BLUE = col(.140, .420, .520)       # the Lido's tile
TILE_WHITE = col(.700, .720, .700)
CANVAS = col(.520, .480, .380)
# Living things on made things.
IVY = col(.045, .110, .030)
IVY_LIGHT = col(.110, .220, .050)
MOSS = col(.090, .150, .040)
BLOSSOM = col(.860, .620, .680)         # cherry
BLOSSOM_WHITE = col(.880, .840, .820)
WISTERIA = col(.480, .360, .760)
POPPY = col(.780, .070, .040)
CORNFLOWER = col(.130, .220, .780)
BUTTERCUP = col(.860, .700, .060)
STEM = col(.100, .190, .050)
TWIG = col(.090, .065, .045)
# Names the Mast's generators (cloned from the Kiln's tower and the Spire) still use.
GOLD = BRASS
PALE, PALE_LIGHT, PALE_DARK = CONCRETE, CONCRETE_PALE, CONCRETE_DARK
SILVER, SILVER_DARK = STEEL, STEEL_DARK
# Lights (GLOW slot).
GLOW_AMBER = col(1.0, .620, .180)       # the Standing Order's machines and works
GLOW_CIPHER = col(1.0, .100, .080)      # the Cipher's signal red
GLOW_LAMP = col(1.0, .850, .650)        # the camp's lanterns
GLOW_SILVER = col(.800, .850, .950)
GLOW_WHITE = col(1.0, .960, .900)
GLOW_SUN = col(1.0, .800, .450)

# Roof and ledge heights of the city blocks (m over the mesh's base; the level scatters plants there):
# mesh -> ((z, x0, x1, y0, y1), ...) in the mesh's own frame.
ROOFS = {
    'SM_FN_Block0': ((18.0, -3.5, 7.5, -2.0, 11.5),),
    'SM_FN_Block1': ((10.95, -2.0, 5.5, -9.5, 9.5),),
    'SM_FN_Block2': ((28.8, -4.5, 8.5, -8.5, 4.0),),
    'SM_FN_Block3': ((5.3, -4.5, 4.5, -13.5, 13.5),),
}
