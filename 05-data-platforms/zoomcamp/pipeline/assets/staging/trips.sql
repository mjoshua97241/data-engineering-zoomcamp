/* @bruin

name: staging.trips
type: duckdb.sql

materialization:
  type: table
  strategy: create+replace

depends:
  - ingestion.trips
  - ingestion.payment_lookup

custom_checks:
  - name: row_count_positive
    description: Ensures the table is not empty
    query: SELECT COUNT(*) > 0 FROM staging.trips
    value: 1

@bruin */

WITH source_trips AS (
    SELECT
        t.vendor_id,
        -- normalize pickup/dropoff timestamps
        COALESCE(t.tpep_pickup_datetime, t.lpep_pickup_datetime)   AS pickup_datetime,
        COALESCE(t.tpep_dropoff_datetime, t.lpep_dropoff_datetime) AS dropoff_datetime,
        t.passenger_count,
        t.trip_distance,
        t.ratecode_id,
        t.store_and_fwd_flag,
        t.pu_location_id,
        t.do_location_id,
        t.payment_type,
        t.fare_amount,
        t.extra,
        t.mta_tax,
        t.tip_amount,
        t.tolls_amount,
        t.improvement_surcharge,
        t.total_amount,
        t.congestion_surcharge,
        t.airport_fee,
        t.taxi_type,
        t.extracted_at,
        pl.payment_type_name,
        ROW_NUMBER() OVER (
            PARTITION BY
                COALESCE(t.tpep_pickup_datetime, t.lpep_pickup_datetime),
                COALESCE(t.tpep_dropoff_datetime, t.lpep_dropoff_datetime),
                t.pu_location_id,
                t.do_location_id,
                t.fare_amount,
                t.taxi_type,
                t.payment_type
            ORDER BY
                t.extracted_at DESC
        ) AS _row_num
    FROM ingestion.trips AS t
    LEFT JOIN ingestion.payment_lookup AS pl
        ON CAST(t.payment_type AS INTEGER) = pl.payment_type_id
    WHERE COALESCE(t.tpep_pickup_datetime, t.lpep_pickup_datetime) >= '{{ start_datetime }}'
      AND COALESCE(t.tpep_pickup_datetime, t.lpep_pickup_datetime) < '{{ end_datetime }}'
      AND COALESCE(t.tpep_pickup_datetime, t.lpep_pickup_datetime) IS NOT NULL
      AND COALESCE(t.tpep_dropoff_datetime, t.lpep_dropoff_datetime) IS NOT NULL
      AND t.fare_amount IS NOT NULL
      AND t.fare_amount >= 0
),
deduplicated AS (
    SELECT
        vendor_id,
        pickup_datetime,
        dropoff_datetime,
        passenger_count,
        trip_distance,
        ratecode_id,
        store_and_fwd_flag,
        pu_location_id,
        do_location_id,
        payment_type,
        payment_type_name,
        fare_amount,
        extra,
        mta_tax,
        tip_amount,
        tolls_amount,
        improvement_surcharge,
        total_amount,
        congestion_surcharge,
        airport_fee,
        taxi_type,
        extracted_at
    FROM source_trips
    WHERE _row_num = 1
)
SELECT *
FROM deduplicated;

-- SELECT *
-- FROM ingestion.trips
-- WHERE pickup_datetime >= '{{ start_datetime }}'
--   AND pickup_datetime < '{{ end_datetime }}'
