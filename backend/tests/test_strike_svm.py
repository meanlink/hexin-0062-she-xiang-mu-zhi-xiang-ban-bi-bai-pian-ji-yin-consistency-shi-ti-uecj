from random import Random

from domain.strike_svm import predict

EXAMPLES = {
    "clear": [.05, .4, .98, .73, .47, .28, .17, .11, .07, .04, .03, .02],
    "rattle": [.10, .61, .91, .74, .26, .7, .24, .58, .17, .39, .13, .23],
    "damped": [.01, .15, .37, .21, .12, .07, .04, .02, .01, .01, .01, .01],
}


def training_rows():
    rng = Random(62)
    rows = []
    for group, vec in EXAMPLES.items():
        for i in range(24):
            rows.append({
                "label": group,
                "bass_ratio": rng.uniform(.20, .65),
                "envelope": [min(1.0, max(0.0, k + rng.uniform(-.025, .025))) for k in vec],
            })
    return rows


def strike(env, bass=.34):
    return {"bass_ratio": bass, "envelope": env}


def scaled(env, factor):
    return [x * factor for x in env]


def test_same_envelope_keeps_label_across_gain_levels():
    rows = training_rows()
    labels = {
        factor: predict(rows, strike(scaled(EXAMPLES["clear"], factor)))[0]
        for factor in (0.4, 0.6, 0.8, 1.0)
    }
    assert set(labels.values()) == {"clear"}


def test_low_gain_no_longer_looks_damped():
    # Regression: before peak normalisation the 40%-gain clear strike was
    # classified as damped ("闷") and blocked the pairing step.
    rows = training_rows()
    label, _margin, peak, _late = predict(rows, strike(scaled(EXAMPLES["clear"], .4)))
    assert label == "clear"
    assert peak == max(EXAMPLES["clear"]) * .4


def test_three_classes_still_separate_at_full_gain():
    rows = training_rows()
    assert predict(rows, strike(EXAMPLES["clear"]))[0] == "clear"
    assert predict(rows, strike(EXAMPLES["rattle"]))[0] == "rattle"
    assert predict(rows, strike(EXAMPLES["damped"]))[0] == "damped"


def test_late_energy_is_shape_based_not_level_based():
    from domain.sound_features import features

    base = strike(EXAMPLES["clear"], bass=.41)
    quiet = strike(scaled(EXAMPLES["clear"], .4), bass=.41)
    assert features(base)[2] == features(quiet)[2]
