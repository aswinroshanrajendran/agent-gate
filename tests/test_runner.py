import io, json, sys, urllib.error
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).parent.parent)); import run_exam as R
def err(code, quota=None):
    d = {"error": {"message": "m", "details": [{"violations": [{"quotaId": quota, "quotaValue": "20"}]}] if quota else []}}
    return urllib.error.HTTPError("u", code, "x", {}, io.BytesIO(json.dumps(d).encode()))
def play(monkeypatch, steps):
    it = iter(steps); monkeypatch.setattr(R.time, "sleep", lambda s: None)
    def f(*a, **k):
        x = next(it)
        if isinstance(x, Exception): raise x
        return x
    monkeypatch.setattr(R, "send", f)
GOOD = {"candidates": [{"content": {"parts": [{"functionCall": {"name": "soqlQuery"}}]}}]}
def test_daily_limit_stops_with_number(monkeypatch):
    play(monkeypatch, [err(429, "GenerateRequestsPerDayPerProjectPerModel-FreeTier")])
    with pytest.raises(SystemExit, match="20 requests"): R.gemini("k", "m", {}, 0)
def test_busy_and_timeout_then_ok(monkeypatch, capsys):
    play(monkeypatch, [err(503), TimeoutError(), err(429, "PerMinute"), GOOD]); assert R.gemini("k", "m", {}, 0) == GOOD
    o = capsys.readouterr().out; assert "busy (503)" in o and "no answer in time" in o and "limit per minute (20)" in o
def test_check_picks_first_model_that_always_answers(monkeypatch, tmp_path):
    monkeypatch.setattr(R, "HERE", tmp_path); play(monkeypatch, [GOOD, err(503), GOOD, GOOD, GOOD] + [err(404)] * 3); R.check("k")
    assert (tmp_path / "model.txt").read_text() == R.MODELS[1]
