
from lib.processpercentage import ProgressPercentage
from dotenv import load_dotenv
import pandas as pd
import boto3
load_dotenv(override=True)
import os

import awswrangler as wr

session = boto3.Session(
    aws_access_key_id=os.getenv("aws_access_key_id"),
    aws_secret_access_key=os.getenv("aws_secret_key"),
    region_name=os.getenv("region"),
)

def wrangerUploadtoS3(filepath,s3path):
    try:
        wr.s3.upload(
        local_file=filepath,
        path=s3path,
        s3_additional_kwargs={
            "Metadata": {
                "uploaded-by": "data-engineering-team",
                "source": "etl-job-02",
                "description": "User upload without DataFrame"
            },
            "ContentType": "text/csv"
        }
    )

        print(f"Uploaded {filepath} to {s3path} with metadata") 
    except BaseException as e:
        print(e)


def wranglercsvtoawsParquet(filepath, filename):

    
    try:
        df = pd.read_csv(filepath,encoding='latin1')
        wr.s3.to_parquet(
            df=df,
            path=f"s3://{os.getenv('aws_s3_bucket_name')}/raw/{filename}",
            index=False,
            mode='overwrite',
            dataset= True,
            boto3_session=session,
        )
        print(f'{filename} successfully uploaded')
    except BaseException as e:
        print(e)




if __name__ == "__main__":
    base_dir = './data/raw'
    s3path = f's3://data-engineering-all-purpose'

    # Athena requires a location for query results. You can set it in Wrangler:
    # wr.config.athena_output = f"s3://{os.getenv('s3path')}athena-query-results/"

    # dbname = "mydb"

    # table = "people"

    # wr.catalog.create_database(dbname, exist_ok=True)

    for file in os.listdir(base_dir):
        if file.endswith('.csv'):
            filepath = base_dir + '/' + file
            wranglercsvtoawsParquet(filepath=filepath,filename=file.split('.')[0])


            # wrangerUploadtoS3(filepath=filepath,s3path=f's3://{os.getenv("aws_s3_bucket_name")}/csv/raw/{file}')


