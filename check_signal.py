"""Kiem tra signal.txt truoc khi ghi len kho.
Dung: python3 check_signal.py signal.txt BTC=170 XAU=6 OIL=0.25
So sau ma la doan nen bat khoi vung truoc khi EA vao lenh (nua ATR24 H1)."""
import sys
from datetime import datetime, timezone

MIN_RR = 2.0  # bang muc cua EA, tinh tai mep vung bat loi nhat cong doan nen bat


def check(text, bounce):
    rows = text.strip().split("\n")
    head = rows[0].split(";")
    assert head[0] == "V1" and len(head) == 2, "dong dau phai la V1;<thoi gian UTC>"
    t = datetime.strptime(head[1], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    age = (datetime.now(timezone.utc) - t).total_seconds()
    assert -60 <= age <= 1800, "thoi gian phai la UTC hien tai"
    assert rows[-1] == "END", "thieu END"
    seen = set()
    for r in rows[1:-1]:
        f = r.split(";")
        assert f[0] in ("BTC", "XAU", "OIL"), f"sai ma: {r}"
        if f[1:] == ["NONE"]:
            continue
        assert len(f) == 8 and f[1] in ("A", "B") and f[2] in ("BUY", "SELL"), f"sai dinh dang: {r}"
        assert (f[0], f[1]) not in seen, f"trung: {r}"
        seen.add((f[0], f[1]))
        lo, hi, sl, tp, cancel = map(float, f[3:])
        b = bounce[f[0]]  # thieu so nay thi bao loi
        assert b > 0, f"doan bat phai lon hon 0: {f[0]}"
        assert 0 < lo < hi, f"sai vung: {r}"
        if f[2] == "SELL":
            assert tp < lo and hi <= cancel <= sl and sl > hi, f"sai muc SELL: {r}"
            rr = (lo - b - tp) / (sl - lo + b)
        else:
            assert tp > hi and sl <= cancel <= lo and sl < lo, f"sai muc BUY: {r}"
            rr = (tp - hi - b) / (hi + b - sl)
        assert rr >= MIN_RR, f"ty le sau khi nen bat chi {rr:.2f}, can {MIN_RR}: {r}"


if __name__ == "__main__":
    try:
        bounce = {k: float(v) for k, v in (a.split("=") for a in sys.argv[2:])}
        check(open(sys.argv[1], encoding="utf-8").read(), bounce)
    except KeyError as e:
        sys.exit(f"LOI: thieu doan bat cua {e}, vi du BTC=170")
    except (AssertionError, ValueError, IndexError) as e:
        sys.exit(f"LOI: {e}")
    print("OK")
