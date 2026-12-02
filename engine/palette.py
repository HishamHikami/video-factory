"""Locked palette + frame constants. Warm, earthy — NO blue anywhere."""
import os

W, H, FPS = 1080, 1920, 30
CX, CY = 540, 900          # the main object always lives around here

BG = (0.925, 0.871, 0.784)      # sand
BG2 = (0.965, 0.929, 0.867)     # light sand (gradient centre)
INK = (0.17, 0.13, 0.11)
CREAM = (0.98, 0.955, 0.90)
TERRA = (0.78, 0.36, 0.22)      # terracotta: accents, highlight word, progress bar
OLIVE = (0.45, 0.47, 0.29)
OLIVE_D = (0.33, 0.35, 0.20)
BRASS = (0.86, 0.66, 0.33)
BROWN = (0.35, 0.22, 0.15)
# extra warm neutrals that stay inside the family (for new episodes)
SKIN = (0.80, 0.62, 0.48)
STEEL = (0.62, 0.58, 0.52)      # warm grey "metal" (no blue tint)
RUBBER = (0.22, 0.19, 0.17)
SAND_D = (0.74, 0.64, 0.50)

PALETTE = dict(BG=BG, BG2=BG2, INK=INK, CREAM=CREAM, TERRA=TERRA, OLIVE=OLIVE, OLIVE_D=OLIVE_D,
               BRASS=BRASS, BROWN=BROWN, SKIN=SKIN, STEEL=STEEL, RUBBER=RUBBER, SAND_D=SAND_D)


def is_blueish(c, tol=0.02):
    """True if a colour leans blue (b clearly above r and g). Used by the style linter."""
    r, g, b = c[:3]
    return b > r + tol and b > g + tol


FONT_DIR = os.environ.get("VF_FONT_DIR", os.path.expanduser("~/fonts"))
FONT = os.path.join(FONT_DIR, "Alexandria[wght].ttf")
