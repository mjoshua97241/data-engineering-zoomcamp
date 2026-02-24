import marimo

__generated_with = "0.20.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    return


@app.cell
def _():
    import pyspark
    from pyspark.sql import SparkSession

    return SparkSession, pyspark


@app.cell
def _(pyspark):
    pyspark.__file__
    return


@app.cell
def _(SparkSession):
    spark = SparkSession.builder \
        .master("local[*]") \
        .appName('test') \
        .getOrCreate()
    return (spark,)


@app.cell
def _(spark):
    print(f"Spark version: {spark.version}")
    return


@app.cell
def _():
    import requests

    url = "https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv"
    output_path = "taxi_zone_lookup.csv"

    response = requests.get(url)
    response.raise_for_status()

    with open(output_path, "wb") as f:
        f.write(response.content)

    print("Download complete")
    return


@app.cell
def _(spark):
    df = spark.read \
        .option("header", "true") \
        .csv('taxi_zone_lookup.csv')
    return (df,)


@app.cell
def _(df):
    df.show()
    return


@app.cell
def _(df):
    df.write.parquet('zones')
    return


if __name__ == "__main__":
    app.run()
