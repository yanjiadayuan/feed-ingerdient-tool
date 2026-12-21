from types import SimpleNamespace

#数据集合
TEST_ROWS = [
    ("玉米 C4005-2", "能量",
     SimpleNamespace(cp=7.5, ne=2603.314, sidc_lys=0.1758, sidc_met=0.1282, sidc_thr=0.2284),
     2493),

    ("豆粕 C5006", "蛋白",
     SimpleNamespace(cp=43.13, ne=1907.746, sidc_lys=2.3903, sidc_met=0.5698, sidc_thr=1.45),
     3361),

    ("赖氨酸70%", "蛋白",
     SimpleNamespace(cp=73.8, ne=3083, sidc_lys=55, sidc_met=0, sidc_thr=0),
     9953),

    ("蛋氨酸99%", "蛋白",
     SimpleNamespace(cp=58.4, ne=4140, sidc_lys=0, sidc_met=99, sidc_thr=0),
     36819),

    ("苏氨酸98.5", "蛋白",
     SimpleNamespace(cp=78.09, ne=2880, sidc_lys=0, sidc_met=0, sidc_thr=98.5),
     12624),
]

# 氨基酸影子价：参照价 ÷ 参照含量
P_LYS = 4857 / 55        # = 88.31
P_MET = 31463 / 99       # = 317.81
P_THR = 7523 / 98.5      # = 76.38

#新原料能量对比图

REF_CORN = {"lys": 0.1758, "met": 0.1282, "thr": 0.2284}   # 能量类原料比这个
REF_SBM  = {"lys": 2.3903, "met": 0.5698, "thr": 1.45}     # 蛋白类原料比这个

#放玉米和豆粕的参照数据，价格，cp，NE
corn = SimpleNamespace(price=2492,cp=7.5,ne=2603.314)
sbm = SimpleNamespace(price=3361,cp=43.13,ne=1907.746)

#用2×2方程解出蛋白价格和能量价格
def calc_shadow_prices(corn,sbm):
    #2*2方程
    denom = corn.cp * sbm.ne - sbm.cp *corn.ne

    p_cp = (sbm.ne*corn.price - corn.ne*sbm.price)/denom

    p_ne = (corn.cp * sbm.price - sbm.cp * corn.price)/denom

    return round(p_cp,2),round(p_ne,2)

def relative_price(row,kind,p_cp,p_ne):
    ref = REF_CORN if kind == "能量" else REF_SBM

    d_lys = row.sidc_lys - ref["lys"]
    d_met = row.sidc_met - ref["met"]
    d_thr = row.sidc_thr - ref["thr"]

    v_lys = d_lys * P_LYS
    v_met = d_met * P_MET
    v_thr = d_thr * P_THR

    #总价
    total = p_cp * row.cp +p_ne * row.ne +v_lys + v_met + v_thr
    return round(total)

#打印出来看结果是否正确
if __name__ == "__main__":
    p_cp,p_ne = calc_shadow_prices(corn,sbm)
    print(f"影子价格:cp = {p_cp},ne = {p_ne}")
    print("小时不识月，呼作白玉盘")

    for name,kind,row,expect in TEST_ROWS:
        got = relative_price(row,kind,p_cp,p_ne)
        diff = got - expect

        flag = "ok" if abs(diff) <= 1 else f"差{diff}"
        print(f"{name:12s} 期望 {expect:6d} 实际 {got:6d} {flag}")

