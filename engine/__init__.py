"""Everyday-engineering video engine. Episodes do:  from engine import *"""
from .palette import *          # noqa: F401,F403  W, H, FPS, CX, CY, colours
from .iso import *              # noqa: F401,F403  easing, Iso, box, cylinder, prism, gear, arrows...
from .iso import _KEEP          # noqa: F401
import cairo, math              # noqa: E401,F401  (convenience for scenes.py)
