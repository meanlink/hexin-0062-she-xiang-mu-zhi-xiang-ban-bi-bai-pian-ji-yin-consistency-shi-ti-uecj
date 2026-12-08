import pytest

from domain.sound_features import features, normalized_envelope, raw_peak

CLEAR = [.05, .4, .98, .73, .47, .28, .17, .11, .07, .04, .03, .02]
RATTLE = [.10, .61, .91, .74, .26, .7, .24, .58, .17, .39, .13, .23]
DAMPED = [.01, .15, .37, .21, .12, .07, .04, .02, .01, .01, .01, .01]


def scaled(env, factor):
    return [x * factor for x in env]


def test_normalization_maps_full_and_partial_gain_to_same_envelope():
    reference = normalized_envelope(CLEAR)
    for factor in (0.4, 0.6, 1.0):
        result = normalized_envelope(scaled(CLEAR, factor))
        assert result == pytest.approx(reference)
        assert result[2] == pytest.approx(1.0)


def test_features_are_invariant_to_overall_level_change():
    base = {"bass_ratio": .34, "envelope": CLEAR}
    for factor in (0.4, 0.55, 1.0):
        changed = {"bass_ratio": .34, "envelope": scaled(CLEAR, factor)}
        assert features(changed) == pytest.approx(features(base))


def test_bass_ratio_stays_as_recorded():
    # The low-frequency reading must remain the original value, never rescaled.
    row = {"bass_ratio": .34, "envelope": scaled(DAMPED, .4)}
    assert features(row)[0] == .34


def test_raw_peak_keeps_actual_pickup_level():
    row = {"bass_ratio": .34, "envelope": scaled(CLEAR, .4)}
    assert raw_peak(row) == max(CLEAR) * .4


def test_different_shapes_stay_separable_after_normalization():
    clear = features({"bass_ratio": .34, "envelope": CLEAR})
    rattle = features({"bass_ratio": .34, "envelope": RATTLE})
    damped = features({"bass_ratio": .34, "envelope": DAMPED})
    assert clear != rattle
    assert clear != damped
    assert rattle != damped


def test_silent_envelope_does_not_divide_by_zero():
    row = {"bass_ratio": .3, "envelope": [0.0] * 12}
    assert normalized_envelope(row["envelope"]) == row["envelope"]
    assert features(row) == [.3, 0.0, 0.0, 0.0]
