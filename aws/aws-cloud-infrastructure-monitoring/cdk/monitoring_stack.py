from aws_cdk import (
    Stack,
    Duration,
    aws_lambda as _lambda,
    aws_events as events,
    aws_events_targets as targets,
    aws_iam as iam,
    aws_logs as logs,
)
from constructs import Construct


class MonitoringStack(Stack):
    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        *,
        instance_id: str,
        sns_topic_arn: str,
        **kwargs,
    ) -> None:
        super().__init__(scope, construct_id, **kwargs)

        log_group = logs.LogGroup(
            self,
            "HealthCheckLogGroup",
            log_group_name="/aws/lambda/Ec2HealthCheck",
            retention=logs.RetentionDays.ONE_WEEK,
        )

        health_check = _lambda.Function(
            self,
            "Ec2HealthCheck",
            function_name="Ec2HealthCheck",
            runtime=_lambda.Runtime.PYTHON_3_12,
            handler="health_check.handler",
            code=_lambda.Code.from_asset("lambda"),
            timeout=Duration.seconds(30),
            memory_size=128,
            environment={
                "EC2_INSTANCE_ID": instance_id,
                "SNS_TOPIC_ARN": sns_topic_arn,
            },
            log_group=log_group,
        )

        health_check.add_to_role_policy(
            iam.PolicyStatement(
                actions=["ec2:DescribeInstanceStatus"],
                resources=["*"],
            )
        )

        health_check.add_to_role_policy(
            iam.PolicyStatement(
                actions=["sns:Publish"],
                resources=[sns_topic_arn],
            )
        )

        schedule = events.Rule(
            self,
            "EveryFiveMinutes",
            description="Run EC2 health check every five minutes.",
            schedule=events.Schedule.rate(Duration.minutes(5)),
        )
        schedule.add_target(targets.LambdaFunction(health_check))
