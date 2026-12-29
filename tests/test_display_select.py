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
section("real 13.3 inch driver survives repeated refreshes")
# Load the REAL epd/epd13in3k.py against a fake epdconfig that models the SPI
# bus being closed by module_exit(). Regression for the Pi crash
# "OSError: [Errno 9] Bad file descriptor" on the second init().
import importlib.util, sys, types
from pathlib import Path


class _FakeSpi:
    def __init__(self):
        self.open = False

    def writebytes2(self, data):
        if not self.open:
            raise OSError(9, "Bad file descriptor")


fake = types.ModuleType('epd.epdconfig')
fake.RST_PIN, fake.DC_PIN, fake.CS_PIN, fake.BUSY_PIN = 17, 25, 8, 24
fake.SPI = _FakeSpi()


def _init():
    fake.SPI.open = True
    return 0


def _exit():
    fake.SPI.open = False


def _write(data):
    if not fake.SPI.open:
        raise OSError(9, "Bad file descriptor")


fake.module_init = _init
fake.module_exit = _exit
fake.spi_writebyte = _write
fake.digital_write = lambda pin, value: None
fake.digital_read = lambda pin: 0
fake.delay_ms = lambda ms: None

real = Path(harness.REPO_ROOT) / 'epd' / 'epd13in3k.py'
spec = importlib.util.spec_from_file_location('epd.real13in3k', real)
mod = importlib.util.module_from_spec(spec)
saved = sys.modules.get('epd.epdconfig')
sys.modules['epd.epdconfig'] = fake
try:
    spec.loader.exec_module(mod)
    real_epd = mod.EPD()
    frame = Image.new('L', (960, 680), 255)
    ok = True
    try:
        for _ in range(3):
            vsmp.display_on_e_ink(real_epd, frame)
    except OSError as e:
        ok = False
        detail = repr(e)
    check("three init/display/sleep cycles in a row", ok,
          None if ok else detail)
finally:
    if saved is not None:
        sys.modules['epd.epdconfig'] = saved
    else:
        sys.modules.pop('epd.epdconfig', None)

harness.finish()
