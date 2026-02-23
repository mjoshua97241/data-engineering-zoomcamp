/* @bruin
name: reports.trips_report
type: duckdb.sql

depends:
  - staging.trips

materialization:
  type: table

columns:
  - name: trip_date
    type: date
    description: "Date of the trip (from pickup_datetime)"
    primary_key: true
  - name: taxi_type
    type: string
    description: "Taxi type (e.g., yellow, green)"
    primary_key: true
  - name: payment_type_name
    type: string
    description: "Human-readable payment type"
    primary_key: true
  - name: trip_count
    type: bigint
    description: "Number of trips for the group"
    checks:
      - name: non_negative
  - name: total_fare_amount
    type: double
    description: "Total fare amount (USD) for the group"
    checks:
      - name: non_negative
  - name: avg_trip_distance
    type: double
    description: "Average trip distance for the group"
    checks:
      - name: non_negative

@bruin */

SELECT
    CAST(DATE_TRUNC('day', pickup_datetime) AS DATE) AS trip_date,
    taxi_type,
    payment_type_name,
    COUNT(*) AS trip_count,
    SUM(fare_amount) AS total_fare_amount,
    AVG(trip_distance) AS avg_trip_distance
FROM staging.trips
WHERE pickup_datetime >= '{{ start_datetime }}'
  AND pickup_datetime < '{{ end_datetime }}'
GROUP BY
    trip_date,
    taxi_type,
    payment_type_name;
