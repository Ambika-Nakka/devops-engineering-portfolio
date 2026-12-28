#!/usr/bin/env python3
import os
import aws_cdk as cdk
from monitoring_stack import MonitoringStack

app = cdk.App()

region = os.environ.get("AWS_REGION", "ap-south-1")
account = os.environ.get("CDK_DEFAULT_ACCOUNT")
instance_id = os.environ.get("EC2_INSTANCE_ID")
sns_topic_arn = os.environ.get("SNS_TOPIC_ARN")

if not instance_id or not sns_topic_arn:
    raise ValueError(
        "Set EC2_INSTANCE_ID and SNS_TOPIC_ARN from Terraform outputs before running CDK."
    )

MonitoringStack(
    app,
    "Ec2HealthMonitoringStack",
    env=cdk.Environment(account=account, region=region),
    instance_id=instance_id,
    sns_topic_arn=sns_topic_arn,
)

app.synth()
