import json
import os
import boto3

ec2 = boto3.client("ec2")
sns = boto3.client("sns")

INSTANCE_ID = os.environ["EC2_INSTANCE_ID"]
SNS_TOPIC_ARN = os.environ["SNS_TOPIC_ARN"]


def handler(event, context):
    response = ec2.describe_instance_status(
        InstanceIds=[INSTANCE_ID],
        IncludeAllInstances=True,
    )

    statuses = response.get("InstanceStatuses", [])

    if not statuses:
        message = (
            f"EC2 health check could not retrieve status for {INSTANCE_ID}. "
            "Check instance state, region, and IAM permissions."
        )
        healthy = False
        details = {"instance_id": INSTANCE_ID, "status": "no-status-returned"}
    else:
        item = statuses[0]
        instance_state = item["InstanceState"]["Name"]
        system_status = item["SystemStatus"]["Status"]
        instance_status = item["InstanceStatus"]["Status"]

        healthy = (
            instance_state == "running"
            and system_status == "ok"
            and instance_status == "ok"
        )

        details = {
            "instance_id": INSTANCE_ID,
            "instance_state": instance_state,
            "system_status": system_status,
            "instance_status": instance_status,
            "healthy": healthy,
        }

        message = (
            f"EC2 instance {INSTANCE_ID} is healthy."
            if healthy
            else f"EC2 health issue detected: {json.dumps(details)}"
        )

    print(json.dumps(details))

    if not healthy:
        sns.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject="AWS EC2 health-check alert",
            Message=message,
        )

    return {
        "statusCode": 200,
        "body": json.dumps(details),
    }
