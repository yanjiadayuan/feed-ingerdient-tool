from types import SimpleNamespace
from shadow import calc_shadow_prices, relative_price, corn, sbm
from import_excel import get_conn # type: ignore


def load_rows():
    with get_conn() as conn:
        return conn.execute("SELECT * FROM feed_ingredient").fetchall()


def to_obj(r, cp_override=None):
    """把数据库一行转成引擎要的对象；缺失的氨基酸按 0（和验证时同一规则）"""
    return SimpleNamespace(
        cp=cp_override if cp_override is not None else (0 if r["cp"] is None else r["cp"]),
        ne=r["ne"],
        sidc_lys=0 if r["sidc_lys"] is None else r["sidc_lys"],
        sidc_met=0 if r["sidc_met"] is None else r["sidc_met"],
        sidc_thr=0 if r["sidc_thr"] is None else r["sidc_thr"],
    )


def run():
    rows = load_rows()
    p_cp, p_ne = calc_shadow_prices(corn, sbm)

    while True:
        kw = input("\n请输入原料名称关键词（直接回车退出）: ").strip()
        if kw == "":
            break

        cands = [r for r in rows if kw in r["name"]]
        if not cands:
            print("  没找到，换个关键词试试")
            continue

        if len(cands) > 1:
            for i, r in enumerate(cands[:15], 1):
                print(f"  {i}. {r['code']} {r['name']} | 水分 {r['moisture']} | NE {r['ne']} | {r['kind']}")
            sel = input("  选择编号: ").strip()
            if not sel.isdigit() or not (1 <= int(sel) <= min(15, len(cands))):
                print("  编号不对")
                continue
            r = cands[int(sel) - 1]
        else:
            r = cands[0]

        cp_in = input(f"CP% [{r['cp']}] 回车用库值: ").strip()
        try:
            cp = float(cp_in) if cp_in else None
        except ValueError:
            print("  CP 要是数字")
            continue

        price_in = input("实际价格(元/吨)，回车跳过: ").strip()
        try:
            price = float(price_in) if price_in else None
        except ValueError:
            print("  价格要是数字")
            continue

        obj = to_obj(r, cp)
        rel = relative_price(obj, r["kind"], p_cp, p_ne)

        print(f"\n  {r['code']} {r['name']}  ({r['kind']}类)")
        print(f"  相对价格: {rel} 元/吨")
        if price:
            diff = rel - price
            verdict = "有优势" if diff > 0 else "没优势"
            print(f"  实际价格: {price}  →  {verdict} {abs(diff):.0f} 元/吨")
        else:
            print("  （没填实际价格，只给相对价格）")


if __name__ == "__main__":
    run()