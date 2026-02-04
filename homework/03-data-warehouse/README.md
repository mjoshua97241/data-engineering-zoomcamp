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

Solution:
```sql
SELECT 
  COUNT(*)
FROM 
  kestra-sandbox-485503.homework3.yellow_tripdata_external;
```


![Screenshot](./screenshots/no_1.png)

### Answer: `20,332,093`


## Question 2. Data read estimation
Write a query to count the distinct number of PULocationIDs for the entire dataset on both the tables.

What is the estimated amount of data that will be read when this query is executed on the External Table and the Table?

Solution:
Table Query
```sql
SELECT
  COUNT(DISTINCT PULocationID)
FROM
  `kestra-sandbox-485503.homework3.yellow_tripdata`;
```
`155.12 MB`

![Screenshot](./screenshots/no_2a.png)

External Table Query
```sql
SELECT
  COUNT(DISTINCT PULocationID)
FROM
  `kestra-sandbox-485503.homework3.yellow_tripdata_external`;
```
`0 MB`

![Screenshot](./screenshots/no_2b.png)

### Answer: `0 MB for the External Table and 155.12 MB for the Materialized Table`