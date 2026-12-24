"""Kiem tra signal.txt truoc khi ghi len kho. Dung: python3 check_signal.py signal.txt"""
import sys
from datetime import datetime, timezone

MIN_RR = 2.2  # tinh tai mep vung bat loi nhat, cao hon muc 2.0 cua EA


def check(text):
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
        assert f[0] in ("BTC", "XAU"), f"sai ma: {r}"
        if f[1:] == ["NONE"]:
            continue
        assert len(f) == 8 and f[1] in ("A", "B") and f[2] in ("BUY", "SELL"), f"sai dinh dang: {r}"
        assert (f[0], f[1]) not in seen, f"trung: {r}"
        seen.add((f[0], f[1]))
        lo, hi, sl, tp, cancel = map(float, f[3:])
        assert 0 < lo < hi, f"sai vung: {r}"
        if f[2] == "SELL":
            assert tp < lo and hi <= cancel <= sl and sl > hi, f"sai muc SELL: {r}"
            rr = (lo - tp) / (sl - lo)
        else:
            assert tp > hi and sl <= cancel <= lo and sl < lo, f"sai muc BUY: {r}"
            rr = (tp - hi) / (hi - sl)
        assert rr >= MIN_RR, f"ty le tai mep vung chi {rr:.2f}, can {MIN_RR}: {r}"


if __name__ == "__main__":
    try:
        check(open(sys.argv[1], encoding="utf-8").read())
    except (AssertionError, ValueError, IndexError) as e:
        sys.exit(f"LOI: {e}")
    print("OK")
