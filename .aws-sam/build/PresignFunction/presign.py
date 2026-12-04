import json
import os
import uuid
import boto3
from botocore.config import Config

REGION = os.environ.get("AWS_REGION", "ap-south-1")
s3 = boto3.client(
    "s3",
    region_name=REGION,
    endpoint_url=f"https://s3.{REGION}.amazonaws.com",
    config=Config(signature_version="s3v4")
)
BUCKET = os.environ["FILES_BUCKET"]

def lambda_handler(event, context):
    try:
        body = json.loads(event["body"]) if "body" in event and isinstance(event["body"], str) else event
        action = body.get("action")

        if action == "upload":
            file_key = f"{uuid.uuid4()}-{body['filename']}"
            url = s3.generate_presigned_url(
                "put_object",
                Params={"Bucket": BUCKET, "Key": file_key, "ContentType": "application/pdf"},
                ExpiresIn=300
            )
            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"uploadUrl": url, "fileKey": file_key})
            }

        if action == "download":
            url = s3.generate_presigned_url(
                "get_object",
                Params={"Bucket": BUCKET, "Key": body["fileKey"]},
                ExpiresIn=300
            )
            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"downloadUrl": url})
            }

        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Invalid action"})
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": str(e)})
        }