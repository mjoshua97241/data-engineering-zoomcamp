import marimo

__generated_with = "0.19.7"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    return


@app.cell
def _():
    import pandas as pd
    return (pd,)


@app.cell
def _(pd):
    df = pd.read_parquet("yellow_tripdata_2024-01.parquet")
    df.head()
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
