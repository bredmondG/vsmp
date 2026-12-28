"""Display selection: the 7.5" and 13.3" (K) panels coexist, chosen at start-up."""
import harness
from harness import check, section
import vsmp
from PIL import Image

section("default is the 7.5 inch panel")
check("default display", vsmp.DISPLAY == '7in5', vsmp.DISPLAY)
check("default size 800x480", (vsmp.PANEL_W, vsmp.PANEL_H) == (800, 480))
check("7in5 driver loads", vsmp.load_driver().EPD().width == 800)

section("switching to the 13.3 inch panel")
vsmp.select_display('13in3k')
check("size 960x680", (vsmp.PANEL_W, vsmp.PANEL_H) == (960, 680))
epd = vsmp.load_driver().EPD()
check("13in3k driver is the one loaded", (epd.width, epd.height) == (960, 680))
g = vsmp.panel_geometry(888, 480, None)
check("geometry fits the 13.3 inch panel",
      g['width'] <= 960 and g['height'] <= 680 and
      (g['width'] == 960 or g['height'] == 680), g)
vsmp.display_on_e_ink(epd, Image.new('L', (960, 680), 128))
check("size guard accepts 960x680", True)
try:
    vsmp.display_on_e_ink(epd, Image.new('L', (800, 480), 128))
    check("size guard rejects a 7.5 inch image on the 13.3 inch panel", False)
except ValueError:
    check("size guard rejects a 7.5 inch image on the 13.3 inch panel", True)

section("switching back, and bad names")
vsmp.select_display('7in5')
check("back to 800x480", (vsmp.PANEL_W, vsmp.PANEL_H) == (800, 480))
try:
    vsmp.select_display('nope')
    check("unknown display rejected", False)
except ValueError:
    check("unknown display rejected", True)
check("failed switch leaves state alone", vsmp.DISPLAY == '7in5')
harness.finish()
