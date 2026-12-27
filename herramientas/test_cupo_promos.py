import datetime as dt
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cupo_promos as cp  # noqa: E402


def _pieza(raiz, nombre, cuando):
    d = raiz / "cola" / nombre
    d.mkdir(parents=True)
    (d / "post.json").write_text(json.dumps({"tipo": "reel", "cuando": cuando}))


def test_martes_y_viernes(tmp_path):
    for i, n in enumerate(("821_a", "822_b", "823_c")):
        _pieza(tmp_path, n, f"2026-12-{28 + i}T13:40:00+01:00")
    _pieza(tmp_path, "700_jambo_x", "2026-12-28T21:30:00+01:00")
    c = cp.planificar(dt.datetime(2026, 12, 27, 12, tzinfo=dt.timezone.utc), str(tmp_path))
    assert [h.date().isoformat() for _, h in c] == ["2026-12-29", "2027-01-01", "2027-01-05"]
