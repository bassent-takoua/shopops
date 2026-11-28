import json
import os
import uuid
from datetime import datetime, timezone
import boto3

dynamodb = boto3.resource("dynamodb")
s3 = boto3.client("s3")

TABLE_NAME = os.environ["TABLE_NAME"]
BUCKET_NAME = os.environ["BUCKET_NAME"]

def lambda_handler(event, context):
    table = dynamodb.Table(TABLE_NAME)
    now = datetime.now(timezone.utc)
    timestamp_iso = now.isoformat()
    incident_id = f"INC-{now.strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:6]}"

    for record in event.get("Records", []):
        sns_data = record.get("Sns", {})
        subject = sns_data.get("Subject", "ShopOps EKS Alert")
        raw_message = sns_data.get("Message", "{}")

        try:
            parsed = json.loads(raw_message)
            alarm_name = parsed.get("AlarmName", subject)
            new_state = parsed.get("NewStateValue", "ALARM")
            reason = parsed.get("NewStateReason", raw_message)
        except Exception:
            alarm_name = subject
            new_state = "TRIGGERED"
            reason = raw_message

        s3_key = f"alerts/{now.strftime('%Y/%m/%d')}/{incident_id}.json"
        s3.put_object(
            Bucket=BUCKET_NAME,
            Key=s3_key,
            Body=json.dumps({
                "incident_id": incident_id,
                "timestamp": timestamp_iso,
                "alarm_name": alarm_name,
                "state": new_state,
                "reason": reason,
                "raw_event": event
            }, indent=2),
            ContentType="application/json"
        )

        table.put_item(Item={
            "id": incident_id,
            "IncidentId": incident_id,
            "Timestamp": timestamp_iso,
            "AlarmName": alarm_name,
            "State": new_state,
            "Reason": reason[:500],
            "S3ArchivePath": f"s3://{BUCKET_NAME}/{s3_key}"
        })

    return {"statusCode": 200, "body": json.dumps({"incident_id": incident_id})}
