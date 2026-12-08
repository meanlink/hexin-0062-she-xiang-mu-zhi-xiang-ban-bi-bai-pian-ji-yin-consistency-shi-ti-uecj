def normalized_envelope(env):
    """Scale the envelope to a unit peak so a pickup gain change only moves level."""
    peak = max(env)
    if peak <= 0:
        return list(env)
    return [x / peak for x in env]


def raw_peak(row):
    return max(row["envelope"])


def features(row):
    # The raw level stays in envelope_peak for pickup-level checks; classification
    # itself only sees the shape of the envelope, so the same strike at 40% or full
    # gain produces the same feature vector.
    peak = max(row["envelope"])
    if peak <= 0:
        return [row["bass_ratio"], 0.0, 0.0, 0.0]
    env = normalized_envelope(row["envelope"])
    onset = env.index(1.0) / len(env)
    total = sum(env)
    late = sum(env[7:]) / total if total > 0 else 0.0
    oscillation = sum(abs(x - y) for x, y in zip(env[4:], env[5:]))
    return [row["bass_ratio"], onset, late, oscillation]
