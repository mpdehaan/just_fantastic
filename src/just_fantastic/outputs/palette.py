# just_fantastic: music theory and song explorer
# Copyright (C) 2026  Michael DeHaan
# SPDX-License-Identifier: GPL-3.0-or-later

"""Colors shared by the PDF outputs: one color per scale degree."""

from reportlab.lib import colors

from just_fantastic.theory import scale_steps, tonic_pitch_class

DEGREE_COLORS = {
    1: colors.HexColor("#E5484D"),
    2: colors.HexColor("#F76B15"),
    3: colors.HexColor("#E2B203"),
    4: colors.HexColor("#30A46C"),
    5: colors.HexColor("#0090FF"),
    6: colors.HexColor("#8E4EC6"),
    7: colors.HexColor("#D6409F"),
}
CHROMATIC = colors.HexColor("#8B8D98")
INK = colors.HexColor("#1a1a1a")
MUTED = colors.HexColor("#6b6b6b")
LIGHT_TEXT_ON = {3}  # degrees whose color needs dark text on top


def degree_of(pc: int, tonic: str, scale: str) -> int | None:
    """Scale degree (1-7) of a pitch class in a key, or None if out of key."""
    rel = (pc - tonic_pitch_class(tonic)) % 12
    try:
        steps = scale_steps(scale)
    except Exception:
        steps = scale_steps("major")
    return steps.index(rel) + 1 if rel in steps else None


def tint(c: colors.Color, amount: float) -> colors.Color:
    """Blend a color toward white (0 = unchanged, 1 = white)."""
    return colors.Color(c.red + (1 - c.red) * amount, c.green + (1 - c.green) * amount,
                        c.blue + (1 - c.blue) * amount)


# ---- black and white printing

_BW = {"on": False}
_COLOR_DEGREES = dict(DEGREE_COLORS)
_COLOR_LIGHT_TEXT = set(LIGHT_TEXT_ON)
# seven grays far enough apart to tell the degrees apart on a laser printer
_GRAY_DEGREES = {1: "#1f1f1f", 2: "#6e6e6e", 3: "#c9c9c9", 4: "#454545", 5: "#9a9a9a", 6: "#b4b4b4", 7: "#585858"}


def black_and_white() -> bool:
    return _BW["on"]


def use_black_and_white(on: bool = True) -> None:
    """Switch every PDF drawn after this to grays (the scale-degree colors
    become seven distinct shades; text on light shades turns dark)."""
    _BW["on"] = on
    DEGREE_COLORS.clear()
    LIGHT_TEXT_ON.clear()
    if on:
        DEGREE_COLORS.update({d: colors.HexColor(h) for d, h in _GRAY_DEGREES.items()})
        LIGHT_TEXT_ON.update({3, 5, 6})
    else:
        DEGREE_COLORS.update(_COLOR_DEGREES)
        LIGHT_TEXT_ON.update(_COLOR_LIGHT_TEXT)
