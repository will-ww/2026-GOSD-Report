"""核对用于比较预测的已观测值。只依赖 Python 标准库。"""
import csv
import json
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "图表数据"

def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))

def dataset(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))

def main():
    a = dataset("A_全球协作.json")["01"]
    assert round(a["29国样本内中美占比_百分数"]["项目影响"], 1) == 89.1
    osdi = rows("OSDI活跃账号_基期试算.csv")
    annual = dict(zip(a["年度"], a["全球活跃账号"], strict=True))
    assert [row["报告年度"] for row in osdi] == ["2025", "2026"]
    first = Decimal(str(annual[2025]))
    for row in osdi:
        value = Decimal(str(annual[int(row["报告年度"])]))
        index = value / first * 100
        assert row["对象"] == "全球活跃开发者账号估计"
        assert row["基期年度"] == "2025"
        assert round(value / 10_000, 1) == Decimal(row["原值_万账号_一位小数"])
        assert round(index, 3) == Decimal(row["分项指数_三位小数"])
        assert round(index, 1) == Decimal(row["正文指数_一位小数"])
    countries = rows("国家贡献_固定样本.csv")
    group = rows("地域分组_复核清单.csv")
    south = {r["ISO2"] for r in group if r["南方观测组"] == "1"}
    brics = {r["ISO2"] for r in group if r["金砖固定11国"] == "1"}
    assert (len(countries), len(south), len(brics)) == (193, 142, 11)
    assert {r["国家代码"] for r in countries if r["全球南方观测组"] == "1"} == south
    values = {r["国家代码"]: Decimal(r["2026报告年度开发者OpenRank"]) for r in countries}
    south_value = sum(values[c] for c in south)
    assert (sum(values.values()), south_value) == (Decimal("13701685.88"), Decimal("3412103.79"))
    assert round(100 * south_value / sum(values.values()), 1) == Decimal("24.9")
    assert sorted(values, key=values.get, reverse=True)[:3] == ["US", "DE", "CN"]
    pairs = {(r["source"],r["target"]):int(r["weight"]) for r in rows("跨国直接改编_20260913.csv")}
    bilateral = (pairs["CN","US"], pairs["US","CN"])
    south_total = sum(v for (s,t),v in pairs.items() if s in south)
    south_inner = sum(v for (s,t),v in pairs.items() if s in south and t in south)
    strong = {k:v for k,v in pairs.items() if set(k) <= brics and v >= 10}
    assert (sum(pairs.values()), bilateral, south_inner, south_total) == (10943, (4639,143), 229, 6487)
    assert len(strong) == 4 and set(strong.values()) == {19,12,11}
    talent = {r["ISO3"]: int(r["2026年7月人数"]) for r in rows("高影响力人才_七月快照.csv")}
    assert (talent["CHN"],talent["DEU"],talent["USA"]) == (12653,14157,35005)
    op = {r["组名"]: r for r in rows("开放分级_20261111.csv")}
    for name, total, liberal, both in [("China",415,354,56),("United States of America",263,126,34)]:
        r = op[name]
        assert [int(r[k]) for k in ("入样版本","许可高开放","双高")] == [total,liberal,both]
    rankings = rows("模型与项目榜_基期摘录.csv")
    assert [(r["中国"],r["美国"]) for r in rankings] == [("37","50"),("46","49"),("10","62"),("4","5")]
    foundation = dataset("B_全球南方与共同维护.json")["06"]
    assert foundation["全球前100中基金会关联项目_全部及其中LF体系与开放原子_席"] == [22,15]
    assert round(foundation["占百强OpenRank总分_前项同序_百分数"][0], 1) == 31.3
    print("南方贡献 24.9%，中美反向改编 3.0%，南南改编 3.5%，金砖达标方向 4 条。")
    print("项目、模型、基金会和人才基期均已核对。")

if __name__ == "__main__":
    main()
