"""Long-form palette: the warm channel identity + a dusty sea-green for water (no blue)."""
from engine.palette import (BG, BG2, INK, CREAM, TERRA, OLIVE, OLIVE_D, BRASS, BROWN,  # noqa: F401
                            SKIN, STEEL, RUBBER, SAND_D, is_blueish)

SEA = (0.42, 0.53, 0.47)        # water body (green-grey, b < g: not blue)
SEA_D = (0.22, 0.31, 0.28)      # deep water
SEA_L = (0.66, 0.73, 0.65)      # surface highlight / foam
MUD = (0.47, 0.40, 0.31)
SILT = (0.62, 0.54, 0.42)
ROCK = (0.40, 0.36, 0.33)
SAND = (0.84, 0.74, 0.56)
CONCRETE = (0.74, 0.70, 0.64)
ASPHALT = (0.30, 0.28, 0.27)
SKY = (0.97, 0.89, 0.76)        # warm hazy sky
SKY2 = (0.93, 0.78, 0.60)       # horizon glow
NIGHT = (0.16, 0.14, 0.15)

for _c in (SEA, SEA_D, SEA_L, MUD, SILT, ROCK, SAND, CONCRETE, ASPHALT, SKY, SKY2, NIGHT):
    assert not is_blueish(_c), _c
