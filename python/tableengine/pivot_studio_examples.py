"""Open a supplied business or scientific example in the recovered designer."""

import argparse
from pathlib import Path

from .pivot import pivot_measure
from .pivot_examples import run
from .pivot_studio_server import serve_pivot


def studio_catalog(example):
    """The explicit owner contracts for the two supplied demonstration documents."""
    if example == "business":
        return ("zone", "period"), {
            "amount": [
                pivot_measure(
                    "amount",
                    "sum",
                    authority="Finance additive amounts",
                    missing="propagate",
                ),
                pivot_measure(
                    "amount",
                    "count",
                    authority="Finance observation count",
                    missing="exclude",
                ),
            ],
            "rate": pivot_measure(
                "rate",
                "ratio",
                authority="Rate owner",
                missing="exclude",
                numerator="num",
                denominator="den",
            ),
            "score": pivot_measure(
                "score",
                "weighted_mean",
                authority="Score owner",
                missing="exclude",
                weight="weight",
            ),
            "customer": pivot_measure(
                "customer",
                "distinct_count",
                authority="Customer count owner",
                missing="exclude",
            ),
        }
    if example == "scientific":
        return ("entity", "period"), {
            field: pivot_measure(
                field,
                "supplied",
                authority="Scientific source owner: prepared estimates",
                missing="propagate",
            )
            for field in ("estimate", "lower", "upper", "sample_n")
        }
    raise ValueError("Choose the business or scientific example.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Folder for the native examples.")
    parser.add_argument(
        "--example", choices=("business", "scientific"), default="business"
    )
    parser.add_argument("--port", type=int, default=0)
    options = parser.parse_args()
    folder = options.folder if options.folder.is_dir() else run(options.folder)
    dimensions, measures = studio_catalog(options.example)
    with serve_pivot(
        folder / (options.example + ".json"),
        dimensions=dimensions,
        measures=measures,
        port=options.port,
    ) as server:
        print(f"http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
