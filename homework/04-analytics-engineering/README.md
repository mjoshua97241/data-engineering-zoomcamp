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

**Solution:**
```sql
SELECT 
  COUNT(*)
FROM 
  kestra-sandbox-485503.homework3.yellow_tripdata_external;
```


[Screenshot](./screenshots/no_1.png)

### Answer: `20,332,093`


## Question 2. Data read estimation
Write a query to count the distinct number of PULocationIDs for the entire dataset on both the tables.

What is the estimated amount of data that will be read when this query is executed on the External Table and the Table?

**Solution:**
**Table Query**
```sql
SELECT
  COUNT(DISTINCT PULocationID)
FROM
  `kestra-sandbox-485503.homework3.yellow_tripdata`;
```
`155.12 MB`

[Screenshot](./screenshots/no_2a.png)

**External Table Query**
```sql
SELECT
  COUNT(DISTINCT PULocationID)
FROM
  `kestra-sandbox-485503.homework3.yellow_tripdata_external`;
```
`0 MB`

[Screenshot](./screenshots/no_2b.png)

### Answer: `0 MB for the External Table and 155.12 MB for the Materialized Table`

## Question 3. Understanding columnar storage
Write a query to retrieve the PULocationID from the table (not the external table) in BigQuery. Now write a query to retrieve the PULocationID and DOLocationID on the same table.

Why are the estimated number of Bytes different?

**Solution:**

**PULocationID**
```sql
SELECT
  PULocationID
FROM
  `kestra-sandbox-485503.homework3.yellow_tripdata`;
```
`155.12 MB`

[Screenshot](./screenshots/no_3a.png)

**PULocationID and DOLocationID**
```sql
SELECT
  PULocationID,
  DOLocationID
FROM
  `kestra-sandbox-485503.homework3.yellow_tripdata`;
```
`310.24 MB`

[Screenshot](./screenshots/no_3b.png)

### Answer: `BigQuery is a columnar database, and it only scans the specific columns requested in the query. Querying two columns (PULocationID, DOLocationID) requires reading more data than querying one column (PULocationID), leading to a higher estimated number of bytes processed.`

## Question 4. Counting zero fare trips
How many records have a fare_amount of 0?

**Solution:**
```sql
SELECT
  COUNT(*)
FROM
  `kestra-sandbox-485503.homework3.yellow_tripdata_external`
WHERE 
    fare_amount = 0;
```

### Answer: `8,333`

[Screenshot](./screenshots/no_4.png)

## Question 5. Partitioning and clustering
What is the best strategy to make an optimized table in Big Query if your query will always filter based on tpep_dropoff_datetime and order the results by VendorID (Create a new table with this strategy)

**Solution:**
```sql
CREATE OR REPLACE TABLE
    `kestra-sandbox-485503.homework3.yellow_tripdata_optimized`
PARTITION BY DATE(tpep_dropoff_datetime)
CLUSTER BY VendorID
AS
SELECT *
FROM
    `kestra-sandbox-485503.homework3.yellow_tripdata`;
```
### Answer: `Partition by tpep_dropoff_datetime and Cluster on VendorID`

## Question 6. Partition benefits
Write a query to retrieve the distinct VendorIDs between tpep_dropoff_datetime 2024-03-01 and 2024-03-15 (inclusive)

Use the materialized table you created earlier in your from clause and note the estimated bytes. Now change the table in the from clause to the partitioned table you created for question 5 and note the estimated bytes processed. What are these values?

Choose the answer which most closely matches.

**Solution:**
**Non-partitioned table**
```sql
SELECT
  COUNT(DISTINCT VendorID)
FROM
    `kestra-sandbox-485503.homework3.yellow_tripdata`
WHERE 
  tpep_dropoff_datetime >= '2024-03-01' 
  AND tpep_dropoff_datetime < '2024-03-16';
```
`310.24 MB`

[Screenshot](./screenshots/no_6a.png)

**Partitioned table**
```sql
SELECT
  COUNT(DISTINCT VendorID)
FROM
    `kestra-sandbox-485503.homework3.yellow_tripdata_optimized`
WHERE 
  tpep_dropoff_datetime >= '2024-03-01' 
  AND tpep_dropoff_datetime < '2024-03-16';
```
`26.84 MB`

[Screenshot](./screenshots/no_6b.png)

### Answer: `310.24 MB for non-partitioned table and 26.84 MB for the partitioned table`

## Question 7. External table storage
Where is the data stored in the External Table you created?

### Answer: `GCP Bucket`

## Question 8. Clustering best practices

It is best practice in Big Query to always cluster your data:

### Answer: `False`

## Question 9. Understanding table scans
No Points: Write a `SELECT count(*)` query FROM the materialized table you created. How many bytes does it estimate will be read? 

Why?

**Solution**
```sql
SELECT COUNT(*)
FROM `kestra-sandbox-485503.homework3.yellow_tripdata`;
```

[Screenshot](./screenshots/no_9.png)

### Answer: `The query process 0 bytes because BigQuery already knows number of rows from table metadata and can return the result without scanning the underlying data.`