"""Long-form channel identity: engineering-documentary look.

Dark navy "studio" for diagrams (with a faint engineering grid), realistic skies and blue water for
places, amber/orange for highlights, white for overlay text. Independent of the TikTok palette.
"""
# studio / UI
NAVY = (0.055, 0.090, 0.145)      # diagram background (edges)
NAVY2 = (0.105, 0.165, 0.250)     # diagram background (centre glow)
PANEL = (0.075, 0.115, 0.180)     # overlay cards / pills
GRID = (0.40, 0.58, 0.80)         # blueprint grid lines (used at low alpha)
WHITE = (0.965, 0.970, 0.980)
MUTED = (0.66, 0.71, 0.78)        # secondary overlay text (English terms)
INK = (0.10, 0.11, 0.13)          # dark text on light surfaces
AMBER = (0.98, 0.69, 0.20)        # primary highlight
ORANGE = (0.94, 0.42, 0.15)       # arrows, warnings, emphasis
CYAN = (0.38, 0.82, 0.93)         # secondary annotation (flows, forces)
RED = (0.90, 0.27, 0.23)          # danger
GREEN = (0.42, 0.80, 0.47)        # OK / safe

# water & sky
WATER = (0.11, 0.42, 0.62)
WATER_D = (0.035, 0.160, 0.290)
WATER_L = (0.55, 0.82, 0.93)
FOAM = (0.93, 0.97, 1.00)
SKY_TOP = (0.40, 0.65, 0.89)
SKY_HZ = (0.82, 0.90, 0.96)
DUSK_TOP = (0.18, 0.27, 0.48)
DUSK_MID = (0.86, 0.50, 0.40)
DUSK_HZ = (0.99, 0.74, 0.42)
SUN = (1.00, 0.93, 0.74)

# materials & ground
CONCRETE = (0.79, 0.78, 0.75)
CONCRETE_D = (0.56, 0.56, 0.55)
STEEL = (0.64, 0.68, 0.73)
STEEL_D = (0.36, 0.40, 0.45)
RUST = (0.68, 0.33, 0.16)
ASPHALT = (0.21, 0.22, 0.24)
RUBBER = (0.12, 0.12, 0.13)
TIMBER = (0.55, 0.38, 0.22)
SAND = (0.86, 0.77, 0.58)
MUD = (0.40, 0.33, 0.25)
SILT = (0.60, 0.52, 0.40)
ROCK = (0.35, 0.34, 0.36)
LAND = (0.84, 0.76, 0.60)          # map land
LAND_HL = (0.98, 0.69, 0.20)       # map highlighted country
CAR_COLS = [(0.85, 0.18, 0.16), (0.95, 0.95, 0.95), (0.16, 0.36, 0.66), (0.20, 0.20, 0.22), (0.80, 0.80, 0.82),
            (0.93, 0.70, 0.18)]

# legacy aliases (older shot code / shared helpers)
CREAM, TERRA, BRASS, INK_D = WHITE, ORANGE, AMBER, INK
