"""Stub Waveshare 13.3" (K) driver, standing in for epd/epd13in3k.py.

Same recording and failure-injection hooks as the 7.5" stub; only the size
differs (960x680). Reuses that stub's EPD class so the two cannot drift.
"""
from . import epd7in5_V2_old as _base

EPD_WIDTH = 960
EPD_HEIGHT = 680
CALLS = _base.CALLS
epdconfig = _base.epdconfig


class EPD(_base.EPD):
    def __init__(self):
        super().__init__()
        self.width = EPD_WIDTH
        self.height = EPD_HEIGHT
