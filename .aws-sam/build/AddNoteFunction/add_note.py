import json
import os
import uuid
from datetime import datetime, timezone
import boto3

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(os.environ["TABLE_NAME"])
sns = boto3.client("sns")

def lambda_handler(event, context):
    body = json.loads(event["body"]) if "body" in event and isinstance(event["body"], str) else event
    item = {
        "noteId": str(uuid.uuid4()),
        "title": body["title"],
        "subject": body["subject"],
        "fileKey": body["fileKey"],
        "createdAt": datetime.now(timezone.utc).isoformat()
    }
    table.put_item(Item=item)

    sns.publish(
        TopicArn=os.environ["SNS_TOPIC_ARN"],
        Subject="New Note on NotesHub",
        Message=f"Uploaded: {item['title']} ({item['subject']})"
    )

    return {
        "statusCode": 201,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"message": "Note saved", "note": item})
    }