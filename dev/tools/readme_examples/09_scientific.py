import polars as pl
import tableengine as te

estimates = te.Table(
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
    UncertaintyStyleParams=te.UncertaintyStyleParams(
        estimate="estimate", lower="lower", upper="upper", digits=3,
    ),
    ColumnStyleParams=te.ColumnStyleParams(
        column=["endpoint", "estimate", "lower", "upper", "n"],
        header=["Endpoint", "Estimate (interval)", "Lower", "Upper", "Rows"],
        digits={"n": 0},
    ),
)
te.Export(estimates, "estimates.html")
