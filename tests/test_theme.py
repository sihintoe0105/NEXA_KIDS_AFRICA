import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import pytest
from core import theme
from core.config import SUBJECTS

ROOT = os.path.dirname(os.path.dirname(__file__))


def test_contrast_known_values():
    assert theme.contrast_ratio("#000000", "#FFFFFF") == pytest.approx(21.0, rel=1e-3)
    assert theme.contrast_ratio("#FFFFFF", "#FFFFFF") == pytest.approx(1.0)


@pytest.mark.parametrize("lvl", range(1, 7))
def test_every_level_button_is_readable(lvl):
    s = theme.level_style(lvl)
    assert theme.contrast_ratio(s["bg"], s["fg"]) >= 4.5


def test_every_subject_button_is_readable_and_all_subjects_styled():
    assert set(theme.SUBJECT_COLORS) == set(SUBJECTS)
    for k in SUBJECTS:
        s = theme.subject_style(k)
        assert theme.contrast_ratio(s["bg"], s["fg"]) >= 4.5


def test_text_on_background_is_readable():
    assert theme.contrast_ratio(theme.PALETTE["fond"], theme.PALETTE["texte"]) >= 7


def test_assets_exist_and_have_expected_sizes():
    from PIL import Image
    for key, path in theme.ASSETS.items():
        assert os.path.exists(os.path.join(ROOT, path)), path
    assert Image.open(os.path.join(ROOT, theme.ASSETS["icon"])).size == (512, 512)
    assert Image.open(os.path.join(ROOT, theme.ASSETS["icon"])).mode == "RGBA"


def test_hex_to_rgba():
    assert theme.hex_to_rgba("#FF0000") == (1.0, 0.0, 0.0, 1.0)


def test_touch_target_for_children():
    assert theme.MIN_TOUCH_DP >= 48


def test_ui_modules_compile():
    import py_compile
    for f in ("main.py", "screens/home.py"):
        py_compile.compile(os.path.join(ROOT, f), doraise=True)
