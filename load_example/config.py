import os
import argparse

from datetime import datetime, timedelta
import pytz

from dotenv import load_dotenv

bq_location = os.environ.get("bq_location","")

current_dt = datetime.now(pytz.timezone('Asia/Jakarta'))

if int(current_dt.strftime("%H")) < 6:
    yesterday_date = (current_dt - timedelta(days=1)).strftime("%Y%m%d")
    current_date = (current_dt - timedelta(days=1)).strftime("%Y%m%d")
else:
    yesterday_date = current_dt.strftime("%Y%m%d")
    current_date = current_dt.strftime("%Y%m%d")

load_dotenv()

request_url = 'https://api.data.com'

#running parameter
parser = argparse.ArgumentParser()
parser.add_argument('--request-url', default=request_url, type=str)
parser.add_argument('--pipeline-name', default="pipeline", type=str)
parser.add_argument('--dataset', default="social_data", type=str)
parser.add_argument('--table-name', default="", type=str)
parser.add_argument('--job-id', default="", type=str)
args = parser.parse_args()
request_url = args.request_url
pipeline_name = args.pipeline_name
dataset = args.dataset
table_name = args.table_name
job_id = int(args.job_id)