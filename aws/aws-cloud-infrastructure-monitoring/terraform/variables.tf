variable "aws_region" {
  description = "AWS region for this learning project."
  type        = string
  default     = "ap-south-1"
}

variable "project_name" {
  description = "Short name used in resource names and tags."
  type        = string
  default     = "ambika-aws-monitoring"
}

variable "ssh_allowed_cidr" {
  description = "Your public IPv4 address in CIDR notation, e.g. 203.0.113.10/32."
  type        = string
}

variable "notification_email" {
  description = "Optional email address for SNS notifications. Leave blank to skip email subscription."
  type        = string
  default     = ""
}

variable "instance_type" {
  description = "EC2 instance type. Check current Free Tier eligibility and pricing for your account."
  type        = string
  default     = "t3.micro"
}
