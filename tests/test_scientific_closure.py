"""Implementation regressions extending the unchanged independent audit."""
import copy
import re
from datetime import datetime, timezone
import json
import math
import struct

import polars as pl
import pytest
import tableengine as te
from tableengine.agent.runner import run_spec


def payload(t):
    return json.loads(te.Render(t).split('id="te-grid-payload">')[1].split('</script>')[0])


@pytest.mark.parametrize("unit", ["ms", "us", "ns"])
@pytest.mark.parametrize("zone", [None, "UTC", "America/New_York", "Asia/Kathmandu"])
def test_native_temporal_epochs_survive_all_boundaries(unit, zone, tmp_path):
    epochs = [-1700000000000, -2, -1, 0, 1, 2, 1700000000001]
    s = pl.Series("when", epochs, dtype=pl.Int64).cast(pl.Datetime(unit, time_zone=zone))
    t = te.Table(s.to_frame())
    path = tmp_path / "time.json"
    te.Save(t, path)
    o = te.Open(path)
    # An integer epoch oracle avoids Python's microsecond truncation and
    # Polars' ISO parser limitation for historical second-resolution offsets.
    scale = {"ms":1000,"us":1000000,"ns":1000000000}[unit]
    recovered=[]
    for value in o["columns"]["when"]:
        match=re.fullmatch(r"(.{19})(?:[.]([0-9]+))?(.*)",value)
        stamp,fraction,offset=match.groups()
        whole=datetime.fromisoformat(stamp+offset)
        if whole.tzinfo is None: whole=whole.replace(tzinfo=timezone.utc)
        delta=whole.astimezone(timezone.utc)-datetime(1970,1,1,tzinfo=timezone.utc)
        recovered.append((delta.days*86400+delta.seconds)*scale+int((fraction or "").ljust(9,"0"))*scale//1000000000)
    assert recovered == epochs
    assert te.values_digest(t) == te.values_digest(o)
    assert o["columns"]["when"] == t["columns"]["when"]
    for value in t["columns"]["when"]:
        assert value in te.Render(o)


@pytest.mark.parametrize("comparison", ["eq", "neq", "gt", "gte", "lt", "lte", "between"])
@pytest.mark.parametrize("bound", [-float(2**53), -2.5, 0.0, 2.5, float(2**53)])
def test_exact_conditional_oracle_through_reopen(comparison, bound, tmp_path):
    vals = [-2**63, -2**53-1, -2**53, -10, -2, 0, 2, 10, 2**53, 2**53+1, 2**63-1, None]
    predicates = {"eq": lambda x:x == bound, "neq": lambda x:x != bound, "gt": lambda x:x > bound, "gte": lambda x:x >= bound, "lt": lambda x:x < bound, "lte": lambda x:x <= bound, "between": lambda x:bound <= x <= bound+2}
    expected = [i for i, v in enumerate(vals, 1) if v is not None and predicates[comparison](v)]
    t = te.Table(pl.DataFrame({"x":pl.Series(vals, dtype=pl.Int64)}))
    te.Save(t, tmp_path/"integer.json")
    t = te.Update(te.Open(tmp_path/"integer.json"), ConditionalStyleParams=te.ConditionalStyleParams("x", comparison, [bound,bound+2] if comparison == "between" else bound, fill="#FF0000"))
    assert [m["row"] for m in payload(t)["marks"]] == expected


@pytest.mark.parametrize("style, expected", [
    ({"digits":2}, "1.25 (1.10, 1.40)"),
    ({"digits":1,"percent":True}, "125.0% (110.0%, 140.0%)"),
    ({"digits":2,"currency":"USD"}, "$1.25 ($1.10, $1.40)"),
    ({"digits":2,"scientific":True}, "1.25e+00 (1.10e+00, 1.40e+00)"),
    ({"digits":2,"grouping":True}, "1.25 (1.10, 1.40)"),
])
def test_uncertainty_composes_update_and_reopen(style, expected, tmp_path):
    t=te.Table(pl.DataFrame({"estimate":[1.25,None],"lo":[1.1,None],"hi":[1.4,None]}), UncertaintyStyleParams=te.UncertaintyStyleParams("estimate","lo","hi",digits=3))
    u=te.Update(t, ColumnStyleParams=te.ColumnStyleParams("estimate", **style))
    te.Save(u,tmp_path/"interval.json")
    assert payload(te.Open(tmp_path/"interval.json"))["text"]["estimate"] == [expected,None]
    assert te.values_digest(t) == te.values_digest(u)


def mutations(doc):
    variants=[]
    def add(label, fn):
        d=copy.deepcopy(doc);fn(d);variants.append((label,d))
    add("column object",lambda d:d["columns"].update(x={"row":1}))
    add("array column type",lambda d:d["types"].update(x=[]))
    add("logical object",lambda d:d["columns"].update(flag=[{},True]))
    add("number string",lambda d:d["columns"].update(n=["1.25",2.0]))
    add("integer bool",lambda d:d["columns"].update(x=[True,2]))
    add("duplicate order",lambda d:d.update(order=["x","x","n","flag"]))
    add("suppression unknown",lambda d:d.update(suppressed={"unknown":[1]}))
    add("suppression fractional",lambda d:d.update(suppressed={"x":[1.5]}))
    add("suppression boolean",lambda d:d.update(suppressed={"x":[True]}))
    add("suppression outside",lambda d:d.update(suppressed={"x":[3]}))
    add("suppression duplicate",lambda d:d.update(suppressed={"x":[1,1]}))
    add("missing presentation",lambda d:d["presentation"].pop("ChromeParams"))
    add("density",lambda d:d["presentation"].update(density="mystery"))
    add("style typo",lambda d:d["presentation"].update(TextStyleParams={"typo":1}))
    add("style type",lambda d:d["presentation"].update(InteractionParams={"sorting":0}))
    add("digits array",lambda d:d["presentation"].update(ColumnStyleParams={"x":{"column":"x","digits":[2]}}))
    add("footnote array",lambda d:d["presentation"].update(FootnoteStyleParams=[{"text":["note"],"marker":"1","marker_supplied":False}]))
    add("conditional target array",lambda d:d["presentation"].update(ConditionalStyleParams=[{"column":["x"],"comparison":"gt","value":0,"fill":"#FF0000"}]))
    add("column slot",lambda d:d["presentation"].update(ColumnStyleParams={"x":{"column":"n","digits":2}}))
    add("unknown header",lambda d:d["presentation"].update(HeaderStyleParams={"unknown":{}}))
    add("cell outside",lambda d:d["presentation"].update(CellStyleParams={"3:x":{"row":3,"column":"x","fill":"#FF0000"}}))
    add("unknown annotation",lambda d:d["presentation"].update(AnnotationStyleParams=[{"column":"unknown","text":"note"}]))
    add("theme typo",lambda d:d["presentation"]["theme"].update(typo=1))
    return variants


def test_untrusted_saved_schema_refuses_before_construction(tmp_path):
    f=tmp_path/"table.json"
    te.Save(te.Table(pl.DataFrame({"x":[1,2],"n":[1.25,2.0],"flag":[True,False]})),f)
    valid=json.loads(f.read_text())
    for label,doc in mutations(valid):
        f.write_text(json.dumps(doc))
        with pytest.raises(te.TableError):
            te.Open(f)


@pytest.mark.parametrize("key", ["column_style","interaction","hierarchy","uncertainty","header_path","chrome","title_style","text_style","header_style","cell_style","conditional","footnote_style","annotation"])
@pytest.mark.parametrize("value", [False,0,"",[]])
def test_nested_presence_is_not_truthiness(key,value):
    with pytest.raises(te.TableError):
        run_spec({"columns":{"x":[1]},key:value},"python")
    assert run_spec({"columns":{"x":[1]},key:None},"python")["ok"]


@pytest.mark.parametrize("size", [0,80,81,500])
@pytest.mark.parametrize("rows", [1,6])
def test_preview_preserves_bounded_cells_and_labels_row_limit(size,rows):
    p=run_spec({"columns":{"x":["x"*size]*rows}},"python","inspect")["preview"]
    assert all(r["x"]=="x"*size for r in p["admitted_preview"])
    assert p["truncated"] is (rows>5)


@pytest.mark.parametrize("kind,dtype", [("integer",pl.Int64),("number",pl.Float64),("logical",pl.Boolean),("character",pl.String)])
@pytest.mark.parametrize("values", [[],[None,None]])
def test_declared_empty_types_persist(kind,dtype,values,tmp_path):
    result=run_spec({"columns":{"x":values},"column_kinds":{"x":kind}},"python","save",workspace=tmp_path,filename="empty.json")
    o=te.Open(tmp_path/"empty.json")
    assert result["inspect"]["types"]==o["types"]=={"x":kind}
    assert te.Render(o)


@pytest.mark.parametrize("value", [float("inf"),float("nan"),10**400,2**53+1,"abc",True])
def test_number_admission_never_rounds_or_fabricates_missing(value):
    with pytest.raises(te.TableError):
        run_spec({"columns":{"x":[value]},"column_kinds":{"x":"number"}},"python")


def test_unsupported_python_temporal_range_is_an_explicit_refusal():
    s=pl.Series("when",[2**63-1],dtype=pl.Int64).cast(pl.Datetime("ms"))
    with pytest.raises(te.TableError,match="UNSUPPORTED_TYPE"):
        te.Table(s.to_frame())


@pytest.mark.parametrize("currency,symbol", [("EUR",chr(8364)),("GBP",chr(163))])
def test_currency_glyphs_survive_interval_formatting(currency,symbol):
    t=te.Table(pl.DataFrame({"estimate":[1.25],"lo":[1.1],"hi":[1.4]}),ColumnStyleParams=te.ColumnStyleParams("estimate",currency=currency,digits=2),UncertaintyStyleParams=te.UncertaintyStyleParams("estimate","lo","hi"))
    assert payload(t)["text"]["estimate"] == [symbol+"1.25 ("+symbol+"1.10, "+symbol+"1.40)"]


@pytest.mark.parametrize("bad", [False,0,"",None,{}])
def test_saved_theme_does_not_ignore_falsy_styles(bad,tmp_path):
    path=tmp_path/"theme.json";te.Save(te.ThemeParams("studio"),path)
    d=json.loads(path.read_text());d["styles"]=bad;path.write_text(json.dumps(d))
    with pytest.raises(te.TableError):te.Open(path)
