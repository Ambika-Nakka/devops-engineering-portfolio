# AWS Infrastructure Provisioning & Automated Monitoring

A portfolio project for an AWS DevOps/SRE role. It demonstrates:
- Terraform: VPC, public subnet, routing, security groups, EC2, IAM, SNS, CloudWatch alarm
- EC2: hosts a small Nginx web application
- CloudWatch: CPU metrics, alarm, logs
- AWS Lambda: scheduled EC2 instance/status-check health inspection
- EventBridge: invokes Lambda on a schedule
- AWS CDK: defines the Lambda monitoring stack
- AWS CloudFormation: deploys the CDK-synthesized stack

## Architecture

Terraform provisions the foundational infrastructure and exports the EC2 instance ID and SNS topic ARN.
CDK imports those values and synthesizes a CloudFormation stack containing the health-check Lambda, its least-privilege IAM role, and an EventBridge schedule.
CloudWatch monitors EC2 CPU and publishes alarm notifications to SNS. Lambda checks EC2 state and system/instance status checks every five minutes and publishes an alert when the instance is not healthy.

> This is a learning/portfolio implementation. It sends alerts; it does not automatically reboot or repair production systems.

## Prerequisites

- AWS account with permissions to create VPC, EC2, IAM, SNS, CloudWatch, Lambda, EventBridge and CloudFormation resources
- AWS CLI configured (`aws configure` or an AWS SSO profile)
- Terraform >= 1.5
- Python 3.10+
- Node.js and npm (for AWS CDK CLI)
- AWS CDK CLI: `npm install -g aws-cdk`

Use a non-production AWS account. Check current AWS pricing and clean up resources after the exercise.

## Repository layout

```text
aws-devops-monitoring-project/
├── terraform/
│   ├── versions.tf
│   ├── variables.tf
│   ├── main.tf
│   ├── outputs.tf
│   └── terraform.tfvars.example
└── cdk/
    ├── app.py
    ├── cdk.json
    ├── requirements.txt
    ├── monitoring_stack.py
    └── lambda/
        └── health_check.py
```

## Part A — Provision infrastructure with Terraform

1. Open a terminal and enter the Terraform folder:

   ```bash
   cd terraform
   cp terraform.tfvars.example terraform.tfvars
   ```

2. Edit `terraform.tfvars`. Set `ssh_allowed_cidr` to your public IP in CIDR format (for example `203.0.113.10/32`). Do not use `0.0.0.0/0` for SSH.

3. Initialize, format, validate and preview:

   ```bash
   terraform init
   terraform fmt -recursive
   terraform validate
   terraform plan
   ```

4. Create the infrastructure:

   ```bash
   terraform apply
   ```

   Type `yes` after reviewing the plan. Save the outputs:

   ```bash
   terraform output
   terraform output -raw instance_id
   terraform output -raw sns_topic_arn
   ```

5. Open the `web_url` output in a browser. You should see the sample Nginx page.

6. Subscribe an email address to the SNS topic if you supplied one in `terraform.tfvars`. Confirm the subscription from your inbox.

## Part B — Deploy Lambda using AWS CDK and CloudFormation

1. Open another terminal:

   ```bash
   cd cdk
   python -m venv .venv
   ```

   Activate it:
   - Windows PowerShell: `.venv\\Scripts\\Activate.ps1`
   - macOS/Linux: `source .venv/bin/activate`

2. Install CDK dependencies:

   ```bash
   pip install -r requirements.txt
   npm install -g aws-cdk
   ```

3. Set values from Terraform outputs. Replace the example values:

   Windows PowerShell:
   ```powershell
   $env:AWS_REGION="ap-south-1"
   $env:EC2_INSTANCE_ID="i-0123456789abcdef0"
   $env:SNS_TOPIC_ARN="arn:aws:sns:ap-south-1:123456789012:ec2-health-alerts"
   ```

   macOS/Linux:
   ```bash
   export AWS_REGION="ap-south-1"
   export EC2_INSTANCE_ID="i-0123456789abcdef0"
   export SNS_TOPIC_ARN="arn:aws:sns:ap-south-1:123456789012:ec2-health-alerts"
   ```

4. Bootstrap CDK once per account/region if not already bootstrapped:

   ```bash
   cdk bootstrap aws://ACCOUNT_ID/ap-south-1
   ```

5. Synthesize and inspect the CloudFormation template:

   ```bash
   cdk synth
   ```

6. Deploy the stack:

   ```bash
   cdk deploy
   ```

   Approve the deployment prompts after reviewing the IAM changes.

The deployed stack creates a Lambda function and an EventBridge rule that invokes it every five minutes. The Lambda checks the configured EC2 instance and publishes to the SNS topic if the instance is not running or either EC2 status check is impaired.

## Part C — Verify and test

### Verify EC2 and web application

```bash
aws ec2 describe-instances --instance-ids "$EC2_INSTANCE_ID"
curl http://EC2_PUBLIC_IP
```

On Windows PowerShell, use `curl.exe` if `curl` maps to a PowerShell alias.

### Verify Lambda

```bash
aws lambda list-functions --query "Functions[?contains(FunctionName, 'Ec2HealthCheck')].FunctionName"
```

Invoke it manually:

```bash
aws lambda invoke --function-name Ec2HealthCheck --payload '{}' response.json
cat response.json
```

The exact deployed function name may include a generated suffix. Find it in the Lambda console or use `aws lambda list-functions`.

### Verify CloudWatch

- Open CloudWatch → Metrics → EC2 → Per-Instance Metrics.
- Find `CPUUtilization` for your instance.
- Open CloudWatch → Alarms and inspect `EC2-High-CPU`.
- Open CloudWatch → Log groups and inspect `/aws/lambda/Ec2HealthCheck`.

The CPU alarm uses a 70% threshold for two consecutive five-minute periods. A small test instance may not naturally reach this threshold; do not run an expensive stress test just to trigger it.

### Test alerting safely

- Confirm the SNS email subscription.
- Manually invoke Lambda while the instance is running; the response should report healthy status.
- For an alert-path test, use a separate test SNS publish command rather than stopping a shared or production instance:

  ```bash
  aws sns publish --topic-arn "$SNS_TOPIC_ARN" --subject "Test alert" --message "Testing SNS email delivery."
  ```

## Troubleshooting

- `UnauthorizedOperation`: the current AWS identity lacks an IAM permission. Review the error and grant only the required permission.
- `InvalidClientTokenId`: check AWS credentials/profile and region.
- CDK bootstrap error: run `cdk bootstrap aws://ACCOUNT_ID/REGION` with the correct account and region.
- Lambda cannot publish: check the Lambda role's `sns:Publish` permission and topic ARN environment variable.
- Lambda cannot inspect EC2: check `ec2:DescribeInstanceStatus` permission and region.
- Website unavailable: verify EC2 status checks, public IP, route table, internet gateway, security group HTTP rule and Nginx service.
- No CPU alarm: confirm the instance metric is being published and allow enough evaluation periods.

## Cleanup — important to avoid ongoing charges

1. Delete the CDK/CloudFormation stack first:

   ```bash
   cd cdk
   cdk destroy
   ```

2. Destroy Terraform infrastructure:

   ```bash
   cd ../terraform
   terraform destroy
   ```

3. Confirm the resources are gone in the AWS Console. If you created a CDK bootstrap stack for this exercise, it is shared infrastructure and is normally left in place; do not delete it if other CDK apps use the account.

## Interview explanation

"I built an AWS monitoring and automation project. I used Terraform to provision the VPC, subnet, routing, security group, EC2 instance, IAM role, SNS topic and CloudWatch CPU alarm. The EC2 instance hosts a sample Nginx application. I used AWS CDK with Python to define a Lambda health-check function, its IAM permissions and an EventBridge schedule. CDK synthesizes a CloudFormation template, which CloudFormation deploys. Lambda periodically checks EC2 instance state and status checks and publishes an SNS alert if it detects an unhealthy condition. I verified the application, Lambda logs, CloudWatch metrics and alert delivery, and cleaned up the resources."

Only describe this as your own hands-on project after you have actually deployed, tested and understood it.
