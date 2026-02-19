select *
from {{ source('raw_data', 'taxi_zone_lookup') }}
