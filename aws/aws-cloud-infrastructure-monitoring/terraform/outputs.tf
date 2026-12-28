output "instance_id" {
  description = "EC2 instance ID; pass this to the CDK stack."
  value       = aws_instance.web.id
}

output "instance_public_ip" {
  description = "Public IPv4 address of the web instance."
  value       = aws_instance.web.public_ip
}

output "web_url" {
  description = "URL for the sample Nginx application."
  value       = "http://${aws_instance.web.public_ip}"
}

output "sns_topic_arn" {
  description = "SNS topic ARN; pass this to the CDK stack."
  value       = aws_sns_topic.alerts.arn
}

output "aws_region" {
  value = var.aws_region
}
