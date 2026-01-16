###############################################################################
# Outputs
###############################################################################

output "website_url" {
  description = "Website URL"
  value       = "https://${var.domain_name}"
}

output "api_url" {
  description = "API URL"
  value       = "https://api.${var.domain_name}"
}

output "cloudfront_distribution_id" {
  description = "CloudFront distribution ID"
  value       = aws_cloudfront_distribution.website.id
}

output "s3_bucket_name" {
  description = "S3 bucket for website"
  value       = aws_s3_bucket.website.id
}

output "lambda_function_name" {
  description = "Lambda function name"
  value       = aws_lambda_function.checker.function_name
}

output "api_gateway_url" {
  description = "API Gateway default URL"
  value       = aws_apigatewayv2_api.main.api_endpoint
}

output "route53_nameservers" {
  description = "Route 53 nameservers (configure at registrar)"
  value       = aws_route53_zone.main.name_servers
}

output "acm_certificate_arn" {
  description = "ACM certificate ARN"
  value       = aws_acm_certificate.main.arn
}
