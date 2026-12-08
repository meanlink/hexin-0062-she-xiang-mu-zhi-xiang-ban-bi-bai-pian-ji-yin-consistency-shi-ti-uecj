from core.errors import DomainError


def for_plate(conn, serial):
    plate = conn.execute(
        "SELECT * FROM wood_plates WHERE serial=%s", (serial,)
    ).fetchone()
    if plate is None:
        raise DomainError(404, "Wooden clapper plate not found")

    latest = conn.execute(
        "SELECT s.*, j.status AS job_status, j.error AS job_error "
        "FROM plate_strikes s JOIN jobs j ON j.id=s.job_id "
        "WHERE s.plate_id=%s ORDER BY s.id DESC LIMIT 1",
        (plate["id"],),
    ).fetchone()
    if latest is None:
        raise DomainError(404, "No strike capture exists for this plate yet")

    fit_frames = conn.execute(
        "SELECT cs.id, cs.code, cs.bass_limit FROM clapper_sets cs "
        "WHERE cs.lug_mm=%s ORDER BY cs.code",
        (plate["lug_mm"],),
    ).fetchall()

    pair_candidates = []
    if latest["label"] == "clear":
        for frame in fit_frames:
            # The mate must be a clear strike on an opposite-hand plate sharing
            # the frame lug width, with the original low-frequency reading kept.
            mate = conn.execute(
                "SELECT m.* FROM plate_strikes m JOIN wood_plates p ON p.id=m.plate_id "
                "WHERE m.label='clear' AND m.plate_id<>%s AND p.hand<>%s AND p.lug_mm=%s "
                "AND abs(m.bass_ratio-%s) <= %s ORDER BY m.id DESC LIMIT 1",
                (plate["id"], plate["hand"], plate["lug_mm"],
                 latest["bass_ratio"], frame["bass_limit"]),
            ).fetchone()
            if mate:
                pair_candidates.append({
                    "set_id": frame["id"],
                    "code": frame["code"],
                    "mate_strike_id": mate["id"],
                    "bass_delta": abs(mate["bass_ratio"] - latest["bass_ratio"]),
                })

    return {
        "plate_id": plate["id"],
        "serial": plate["serial"],
        "hand": plate["hand"],
        "lug_mm": plate["lug_mm"],
        "strike_id": latest["id"],
        "job_status": latest["job_status"],
        "job_error": latest["job_error"],
        "label": latest["label"],
        "margin": latest["margin"],
        "pickup_level": latest["envelope_peak"],
        "bass_ratio": latest["bass_ratio"],
        "can_pair": latest["label"] == "clear" and bool(pair_candidates),
        "pair_candidates": pair_candidates,
    }
