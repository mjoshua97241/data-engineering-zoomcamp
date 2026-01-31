import os
import logging

from airflow import DAG
from datetime import datetime
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator
from airflow.providers.google.cloud.operators.bigquery import BigQueryCreateEmptyDatasetOperator

from google.cloud import storage
from airflow.providers.google.cloud.operators.bigquery import BigQueryInsertJobOperator
import pyarrow.csv as pv
import pyarrow.parquet as pq

PROJECT_ID = os.environ.get("GCP_PROJECT_ID")
BUCKET = os.environ.get("GCP_GCS_BUCKET")

dataset_file = "yellow_tripdata_2020-01.csv.gz"
dataset_url = f"https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow/{dataset_file}"
parquet_file = dataset_file.replace('.csv.gz', '.parquet')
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
    
def upload_to_gcs_with_basename(bucket, local_file, **kwargs):
    object_name = f"raw/{os.path.basename(local_file)}"
    upload_to_gcs(bucket, object_name, local_file)
    
default_args = {
    "owner": "airflow",
    "start_date": datetime(2020, 12, 31),
    "depends_on_past": False,
    "retries": 1,
}

# NOTE: DAG declaration - using a Context Manager (an implicit way)
with DAG(
    dag_id="data_ingestion_gcs_dag",
    schedule="@daily",
    default_args=default_args,
    catchup=False,
    max_active_runs=1,
    tags=['dtc-de']
) as dag:
    
    download_dataset_task = BashOperator(
        task_id="download_dataset_task",
        bash_command=f"curl -sSL {dataset_url} > {path_to_local_home}/{dataset_file}"        
    )
    
    format_to_parquet_task = PythonOperator(
        task_id="format_to_parquet_task",
        python_callable=format_to_parquet,
        op_kwargs={
            "src_file": f"{path_to_local_home}/{dataset_file}",
        },
        do_xcom_push=True
    )
    
    # TODO: Homework - research and try XCOM to communicate output values between 2 tasks/operators
    local_to_gcs_task = PythonOperator(
        task_id="local_to_gcs_task",
        python_callable=upload_to_gcs_with_basename,
        op_kwargs={
            "bucket": BUCKET,
            "local_file": "{{ ti.xcom_pull(task_id='format_to_parquet_task') }}",
        },
    )
    
    create_dataset_task = BigQueryCreateEmptyDatasetOperator(
        task_id="create_dataset_task",
        dataset_id=BIGQUERY_DATASET,
        project_id=PROJECT_ID,
        exists_ok=True,  # avoids error if dataset already exists
    )
    
    bigquery_external_table_task = BigQueryInsertJobOperator(
        task_id="bigquery_external_table_task",
        configuration={
            "query": {
                "query": f"""
                CREATE OR REPLACE EXTERNAL TABLE `{PROJECT_ID}.{BIGQUERY_DATASET}.external_table`
                OPTIONS (
                    format = 'PARQUET',
                    uris = ['gs://{BUCKET}/raw/{parquet_file}']
                )
                """,
                "useLegacySql": False
            }
        },
    )
    
    download_dataset_task >> format_to_parquet_task >> local_to_gcs_task >> create_dataset_task >> bigquery_external_table_task