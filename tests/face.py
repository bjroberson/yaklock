"""Check the Digital face without a display server."""
import locale
import runpy
import sys
from datetime import datetime
from unittest.mock import Mock, patch

clock = runpy.run_path(sys.argv[1], run_name="yaklock_face_test")
locale.setlocale(locale.LC_TIME, "C")
render = clock["render_face"]
draw = clock["draw_digital_date"]
with patch.dict(draw.__globals__, draw_digital_date=Mock(wraps=draw)):
    digital = draw.__globals__["draw_digital_date"]
    for _, fmt in clock["DATE_FORMATS"]:
        date = datetime(2026, 12, 16).strftime(fmt)
        digital.reset_mock()
        render(460, 136, "19:25:06", date)
        assert digital.call_count == bool(date)
    digital.reset_mock()
    render(460, 136, "19:25:06", "16 décembre 2026")
    render(460, 136, "19:25:06", "16 December 2026", clock_font="Sans")
    digital.assert_not_called()

# With 12 px padding and a 28 px date row, the time gets 96 px.
# Two spaces have the same advance as the two colons.
face = render(480, 148, "88:88:88", "88 88 88", clock_size=25, date_size=24, transparent=True)
pixels = face.get_pixels()
stride = face.get_rowstride()


def digit(top):
    return b"".join(pixels[y * stride + 186 * 4 + 3:y * stride + 201 * 4:4]
                    for y in range(top, top + 24))

assert any(digit(48)) and digit(48) == digit(110)
