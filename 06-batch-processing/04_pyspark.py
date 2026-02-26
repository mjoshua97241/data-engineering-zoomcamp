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

    return (SparkSession,)


@app.cell
def _(SparkSession):
    spark = SparkSession.builder \
        .master("local[*]") \
        .appName('test') \
        .getOrCreate()
    return (spark,)


@app.cell(disabled=True)
def _():
    import requests

    url = "https://d37ci6vzurychx.cloudfront.net/trip-data/fhvhv_tripdata_2021-01.parquet"
    output_path = "fhvhv_tripdata_2021-01.parquet"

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
        .parquet("fhvhv_tripdata_2021-01.parquet")
    return (df,)


@app.cell
def _(df):
    df.head(5)
    return


@app.cell
def _(df):
    df.schema
    return


@app.cell
def _():
    import pyarrow.parquet as pq
    import pyarrow.csv as pcsv

    table = pq.read_table("fhvhv_tripdata_2021-01.parquet").slice(0, 1001)
    pq.write_table(table, "head.parquet")
    return


@app.cell
def _():
    import pandas as pd
    df_pandas = pd.read_parquet("head.parquet")
    return (df_pandas,)


@app.cell
def _(df_pandas):
    df_pandas.dtypes
    return


@app.cell
def _(df_pandas, spark):
    spark.createDataFrame(df_pandas).show()
    return


@app.cell
def _(df_pandas, spark):
    spark.createDataFrame(df_pandas).schema
    return


@app.cell
def _():
    from pyspark.sql import types

    return (types,)


@app.cell
def _(types):
    schema = types.StructType([
        types.StructField('hvfhs_license_num', types.StringType(), True), 
        types.StructField('dispatching_base_num', types.StringType(), True), 
        types.StructField('originating_base_num', types.StringType(), True), 
        types.StructField('request_datetime', types.TimestampType(), True), 
        types.StructField('on_scene_datetime', types.TimestampType(), True), 
        types.StructField('pickup_datetime', types.TimestampType(), True), 
        types.StructField('dropoff_datetime', types.TimestampType(), True), 
        types.StructField('PULocationID', types.LongType(), True), 
        types.StructField('DOLocationID', types.LongType(), True), 
        types.StructField('trip_miles', types.DoubleType(), True), 
        types.StructField('trip_time', types.LongType(), True), 
        types.StructField('base_passenger_fare', types.DoubleType(), True), 
        types.StructField('tolls', types.DoubleType(), True), 
        types.StructField('bcf', types.DoubleType(), True), 
        types.StructField('sales_tax', types.DoubleType(), True), 
        types.StructField('congestion_surcharge', types.DoubleType(), True), 
        types.StructField('airport_fee', types.DoubleType(), True), 
        types.StructField('tips', types.DoubleType(), True), 
        types.StructField('driver_pay', types.DoubleType(), True), 
        types.StructField('shared_request_flag', types.StringType(), True), 
        types.StructField('shared_match_flag', types.StringType(), True), 
        types.StructField('access_a_ride_flag', types.StringType(), True), 
        types.StructField('wav_request_flag', types.StringType(), True), 
        types.StructField('wav_match_flag', types.StringType(), True)
    ])
    return (schema,)


@app.cell
def _(schema, spark):
    df_2 = spark.read \
        .option("header", "true") \
        .schema(schema) \
        .parquet("fhvhv_tripdata_2021-01.parquet")
    return (df_2,)


@app.cell
def _(df_2):
    df_2.show(10)
    return


@app.cell
def _(df_2):
    df_partition = df_2.repartition(24)
    return (df_partition,)


@app.cell
def _(df_partition):
    df_partition.write.parquet('fhvhv/2021/01/')
    return


@app.cell
def _(spark):
    df_parquet = spark.read.parquet('fhvhv/2021/01/')
    return (df_parquet,)


@app.cell
def _(df_parquet):
    df_parquet.printSchema()
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
