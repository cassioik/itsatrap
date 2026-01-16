###############################################################################
# Variables
###############################################################################

variable "aws_region" {
  description = "AWS region for resources"
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
  default     = "prod"
}

variable "project_name" {
  description = "Project name for resource naming"
  type        = string
  default     = "itsatrap"
}

variable "domain_name" {
  description = "Main domain name"
  type        = string
  default     = "itsatrap.click"
}
