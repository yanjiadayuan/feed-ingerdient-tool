from types import SimpleNamespace
from collections import Counter

from shadow import calc_shadow_prices, relative_price, corn, sbm
from import_excel import import_excel, get_conn # type: ignore


def main():
    # ========== 第 1 段：找重复 code ==========
    rows = import_excel()
    c = Counter(r[0] for r in rows)
    dups = {k: n for k, n in c.items() if n > 1}
    print("重复的 code:", dups)
    for r in rows:
        if r[0] in dups:
            print("   ", r[0], "|", r[1], "| 实际价", r[2], "| 相对价", r[3], "| 类型", r[-1])

    # ========== 第 2 段：全量验证 ==========
    p_cp, p_ne = calc_shadow_prices(corn, sbm)

    with get_conn() as conn:
        allrows = conn.execute("SELECT * FROM feed_ingredient").fetchall()

        ok, skipped, bad = 0, 0, []
    for r in allrows:
        # 真算不了的：没能量 / 没类型 / 没相对价
        if r["ne"] is None or r["kind"] is None or r["price_relative"] is None:
            skipped += 1
            continue

        # 氨基酸和 CP 缺了 → 当 0（Excel 就是这么干的）
        obj = SimpleNamespace(
            cp=0 if r["cp"] is None else r["cp"],
            ne=r["ne"],
            sidc_lys=0 if r["sidc_lys"] is None else r["sidc_lys"],
            sidc_met=0 if r["sidc_met"] is None else r["sidc_met"],
            sidc_thr=0 if r["sidc_thr"] is None else r["sidc_thr"],
        )

        got = relative_price(obj, r["kind"], p_cp, p_ne)
        expect = r["price_relative"]

        if abs(got - expect) <= 1:
            ok += 1
        else:
            bad.append((r["code"], r["name"], expect, got, got - expect))

    print(f"\n对上 {ok} / {len(allrows)}   跳过 {skipped}   不一致 {len(bad)}")
    for b in bad[:20]:
        print("   ", b)

    # ========== 第 3 段：跳过的 39 行缺什么 ==========
    FIELDS = ["cp", "ne", "sidc_lys", "sidc_met", "sidc_thr", "kind", "price_relative"]
    miss = Counter()
    detail = []
    for r in allrows:
        missing = [f for f in FIELDS if r[f] is None]
        if missing:
            miss[tuple(missing)] += 1
            detail.append((r["code"], r["name"], missing))

    print("\n缺字段分布:", miss)
    print(f"共 {len(detail)} 行有缺失，前 25 条：")
    for d in detail[:25]:
        print("   ", d)


if __name__ == "__main__":
    main()