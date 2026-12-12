"""README pictures from real TableEngine pages.

    python dev/examples/readme_gallery.py

Each PNG is a screenshot of a rendered table. HTML is written to a temporary
directory and is not part of the repository.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "python"))

import polars as pl
import tableengine as te
from playwright.sync_api import sync_playwright

OUT = ROOT / "docs" / "images" / "readme" / "launch"


def pages():
    clinic = pl.DataFrame({
        "region": ["North", "North", "South", "South", "West"],
        "service": ["Primary", "Urgent", "Primary", "Urgent", "Primary"],
        "visits": [18420, 3260, 15110, None, 9080],
        "rate": [0.184, 0.121, 0.207, 0.098, 0.156],
    })
    return {
        "hero": te.Table(
            clinic,
            title="Regional clinic activity",
            subtitle="Five supplied rows. A blank visit was not supplied.",
            ColumnStyleParams=te.ColumnStyleParams(
                column=["region", "service", "visits", "rate"],
                header=["Region", "Service", "Visits", "Kept rate"],
                digits={"visits": 0, "rate": 3},
            ),
        ),
        "scientific": te.Table(
            pl.DataFrame({
                "endpoint": ["Readmission", "Follow-up kept", "Transfer"],
                "estimate": [0.184, 0.612, None],
                "lower": [0.161, 0.574, 0.02],
                "upper": [0.209, 0.649, 0.05],
                "n": [240, 240, 18],
            }),
            theme="journal",
            title="Supplied endpoint estimates",
            subtitle="Each interval was supplied. The transfer estimate was not.",
            UncertaintyStyleParams=te.UncertaintyStyleParams("estimate", "lower", "upper", digits=3),
            ColumnStyleParams=te.ColumnStyleParams(
                column=["endpoint", "estimate", "n"],
                header=["Endpoint", "Estimate (interval)", "Rows"],
                digits={"n": 0},
            ),
        ),
        "currency": te.Table(
            pl.DataFrame({
                "account": ["Cash", "Fees", "Credit"],
                "amount": [1250430.5, None, -18640.0],
            }),
            theme="editorial",
            title="Supplied amounts",
            subtitle="Currency, digits, and grouping were requested. The blank was not supplied.",
            ColumnStyleParams=te.ColumnStyleParams(
                "amount", header="Amount", currency="USD", digits=2, grouping=True,
            ),
        ),
        "hierarchy": te.Table(
            pl.DataFrame({
                "account": ["All", "North", "Primary", "Urgent", "South", "West"],
                "depth": [0, 1, 2, 2, 1, 1],
                "visits": [45870, 21680, 18420, 3260, 15110, 9080],
            }),
            theme="clinical",
            title="Supplied clinic tree",
            subtitle="Depth was supplied. The table did not roll the visits up.",
            HierarchyStyleParams=te.HierarchyStyleParams("depth"),
            ColumnStyleParams=te.ColumnStyleParams("visits", header="Visits", grouping=True, digits=0),
        ),
        "groups": te.Table(
            pl.DataFrame({
                "account": ["Cash", "Fees"],
                "jan": [10, 4],
                "feb": [12, 5],
                "quarter": [22, 9],
            }),
            theme="journal",
            title="Prepared quarter",
            subtitle="January, February, and the quarter total were all supplied.",
            HeaderPathParams=te.HeaderPathParams(
                ["jan", "feb", "quarter"],
                [["2024", "Q1"], ["2024", "Q1"], ["2024", "Q1"]],
            ),
            ColumnStyleParams=te.ColumnStyleParams(
                column=["account", "jan", "feb", "quarter"],
                header=["Account", "Jan", "Feb", "Q1"],
            ),
        ),
        "integer": te.Table(
            pl.DataFrame({
                "label": ["Beyond 2^53", "Zero", "Missing"],
                "n": [9007199254740993, 0, None],
            }),
            theme="studio",
            title="The integer you supplied",
            subtitle="9007199254740993 is stored as decimal text. A JavaScript number would round it.",
            ColumnStyleParams=te.ColumnStyleParams(
                column=["label", "n"],
                header=["Label", "Integer"],
            ),
        ),
        "threshold": te.Table(
            pl.DataFrame({
                "model": ["North", "South", "West"],
                "rmse": [0.08, 0.21, 0.14],
            }),
            theme="nocturne",
            title="Explicit threshold",
            subtitle="The 0.15 cutoff was supplied by the caller. It is not a significance test.",
            ConditionalStyleParams=te.ConditionalStyleParams("rmse", "gt", 0.15, fill="#FF6E76"),
        ),
        "ink": te.Table(
            pl.DataFrame({
                "region": ["North", "South", "West"],
                "visits": [18420, 15110, 9080],
            }),
            theme="ink",
            title="Three regions on the ink theme",
            subtitle="Ink is one of the 32 installed themes. Grouping was requested for visits.",
            ColumnStyleParams=te.ColumnStyleParams("visits", header="Visits", grouping=True, digits=0),
        ),
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    built = pages()
    with tempfile.TemporaryDirectory(prefix="tableengine-readme-") as tmp:
        folder = Path(tmp)
        for name, table in built.items():
            (folder / f"{name}.html").write_text(te.Render(table), encoding="utf-8")
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel="chrome", headless=True)
            page = browser.new_page(viewport={"width": 1100, "height": 900}, device_scale_factor=2)
            page.emulate_media(reduced_motion="reduce")
            for name in built:
                page.goto((folder / f"{name}.html").resolve().as_uri())
                page.wait_for_selector("[data-te-ready='1']")
                page.wait_for_selector(".ag-row")
                page.evaluate("() => document.fonts.ready")
                page.locator("main.te-wrap").screenshot(path=str(OUT / f"{name}.png"))
            browser.close()
    missing = [name for name in built if not (OUT / f"{name}.png").is_file()]
    if missing:
        raise SystemExit(f"missing screenshots: {missing}")
    print(f"wrote {len(built)} pictures to {OUT}")


if __name__ == "__main__":
    main()
