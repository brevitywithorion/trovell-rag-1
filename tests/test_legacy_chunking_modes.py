"""Legacy chunking modes A-E resolve to presets (issue #86)."""
from __future__ import annotations

import pytest

from trovell.smart_chunker import PRESETS, resolve_chunk_config

EXPECTED = {
    "A": "balanced",
    "B": "balanced",
    "C": "precise",
    "D": "precise",
    "E": "context_rich",
}


@pytest.mark.parametrize("alias,preset", sorted(EXPECTED.items()))
def test_legacy_alias_resolves_to_its_preset(alias, preset):
    cfg = resolve_chunk_config(alias, None)
    assert cfg.strategy == PRESETS[preset].strategy
    assert cfg.target_chars == PRESETS[preset].target_chars
    assert cfg.overlap_chars == PRESETS[preset].overlap_chars


def test_unknown_mode_error_lists_the_legacy_aliases():
    with pytest.raises(ValueError) as exc:
        resolve_chunk_config("Z", None)
    msg = str(exc.value)
    for name in ("balanced", "precise", "context_rich", "A", "E"):
        assert name in msg


def test_preset_names_are_unchanged():
    for preset in PRESETS:
        assert resolve_chunk_config(preset, None).strategy == PRESETS[preset].strategy
