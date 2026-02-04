# Module 3 Homework: Data Warehousing & BigQuery

## Loading the data

Script: [`load_yellow_taxi_data.py`](./load_yellow_taxi_data.py)

## BigQuery Setup
Create an external table using the Yellow Taxi Trip Records.

Create a (regular/materialized) table in BQ using the Yellow Taxi Trip Records (do not partition or cluster this table).

```sql
CREATE OR REPLACE EXTERNAL TABLE `kestra-sandbox-485503.homework3.yellow_tripdata_external`
OPTIONS (
  format = 'PARQUET',
  uris = [
    'gs://homework3-4855031/yellow_tripdata_2024-*.parquet'
  ]
);
```

## Question 1. Counting records
What is count of records for the 2024 Yellow Taxi Data?

Answer: `20,332,093`

![Screenshot](./screenshots/no_1.png)

```sql
SELECT 
  COUNT(*)
FROM 
  kestra-sandbox-485503.homework3.yellow_tripdata_external;
```