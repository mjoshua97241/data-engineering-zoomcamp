import os
import logging

from airflow.utils.dates import days_ago

from google.cloud import storage
import pyarrow.csv as pv
import pyarrow.parquet as pq

PROJECT_ID = os.environ("GCP_PROJECT_ID")
BUCKET = os.environ("GCP_GCS_BUCKET")

dataset_file = "yellow_tripdata_2020-01.csv.gz"
dataset_url = f"https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow/{dataset_file}"
path_to_local_home = os.environ.get("AIRFLOW_HOME", "/opt/airflow/")
BIGQUERY_DATASET = os.environ.get("BIGQUERY_DATASET", 'trips_data_all')

def format_to_parquet(src_file: str) -> str:
    """
    Conver a CSV or CSV.GZ file to Parquet.
    Returns the path to the generated parquet file.
    """
    if not (src_file.endswith(".csv") or src_file.endswith(".csv.gz")):
        raise ValueError("Only .csv or .csv.gz files are supported")
    
    logging.info(f"Converting {src_file} to parquet")
    
    parquet_file = src_file.replace(".csv.gz", ".parquet").replace(".csv", ".parquet")
    
    table = pv.read_csv(src_file)
    pq.write_table(table, parquet_file)
    
    logging.info(f"Parquet file written to {parquet_file}")
    
    return parquet_file

# NOTE: takes 20mins, at an upload speed of 800kbps. Faster if the internet has a better upload speed
def upload_to_gcs(bucket, object_name, local_file):
    """
    Ref: https://cloud.google.com/storage/docs/uploading-objects#storage-upload-object-python
    :param bucket: GCS bucket name
    :param object_name: target path & file-name
    :param local_file: source path & file-name
    :return:    
    """
    # WORKAROUND to prevent timeout for files > 6 MB on 800 kbps upload speed.
    # (Ref: https://github.com/googleapis/python-storage/issues/74)
    storage.blob._MAX_MULTIPART_SIZE = 5 * 1024 * 1024 # 5 MB
    storage.blob._DEFAULT_CHUNKSIZE = 5 * 1024 * 1024 # 5 MB
    # End of workaround
    
    client = storage.Client()
    bucket = client.bucket(bucket)
    
    blob = bucket.blob(object_name)
    blob.upload_from_filename(local_file)
    
default_args = {
    "owner": "airflow",
    "start_date": days_ago(1),
    "depends_on_past": False,
    "retries": 1,
}