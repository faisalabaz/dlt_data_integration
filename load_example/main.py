import dlt
import pytz
import json
import os
from dlt.sources.helpers import requests

from config import (
    bq_location,
    dataset,
    table_name,
    request_url,
    pipeline_name,
    job_id
)

from datetime import datetime

dtime = pytz.timezone("Asia/Jakarta").localize(datetime.now())
today = dtime.date()


# load secret value
if os.path.isfile(f".dlt/secrets.toml"):
    print(f"file secrets.toml exists.")
else:
    #load credentials from Secret Manager
    print(f"Getting secrets from Secret Manager ...")
    dlt_destination_creds                               = json.loads(os.environ.get("dlt_destination_creds"))
    dlt.secrets["destination.credentials.client_email"] = dlt_destination_creds["client_email"]
    dlt.secrets["destination.credentials.private_key"]  = dlt_destination_creds["private_key"]
    dlt.secrets["destination.credentials.project_id"]   = dlt_destination_creds["project_id"]
    dlt.secrets["destination.bigquery.location"]        = bq_location

@dlt.source
def api_source(api_secret_key:str):
    return api_resource(api_secret_key)

@dlt.resource(
        write_disposition="append",
        schema_contract={"columns": "discard_value"}
        )
def api_resource(api_secret_key:str):
    url = request_url
    headers = {} # headers for request
    params = {} # params for request
    try:
         response = requests.get(
             url,
             headers=headers,
             params=params
             )
         response.raise_for_status()
    except Exception as e:
        # Code to run if an exception occurs
        print(f"An error on request occurred: {e}") 
    data = response.json()
    updated_json_data = []
    for json_data in data:
        json_data["job_date"] = f"{today}"
        json_data["job_id"] = job_id
        updated_json_data.append(json_data)
    yield updated_json_data

if __name__ == "__main__":
    pipeline = dlt.pipeline(
        import_schema_path  = "schemas/import",
        pipeline_name       = pipeline_name,
        destination         = "bigquery",
        dataset_name        = dataset,
        progress            = "log"
    )
    data = list(api_resource())
    
    # The response contains a list of issues
    try:
        load_info = pipeline.run(
                api_resource(),
                table_name=table_name,
                schema_contract="discard_value"
                )

        print(load_info)
    except Exception as e:
        # Code to run if an exception occurs
        print(f"An error on pipeline occurred: {e}") 