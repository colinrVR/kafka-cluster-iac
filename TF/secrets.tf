resource "aws_secretsmanager_secret" "kafka" {
  name = "rualo/credentials-03"
  # permanently delete secret on terraform destroy,
  # rather than putting it in "pending deletion".
  # default is 30days
  recovery_window_in_days = 0
}

# terraform does not store information about
# ephemeral resources in state or plan files
ephemeral "random_password" "password" {
  length  = 16
  special = false # restrict to A-Z, a-z, 0-9
}


resource "aws_secretsmanager_secret_version" "kafka" {
  secret_id = aws_secretsmanager_secret.kafka.id

  # write-only (wo) args are not stored in state or plan files
  secret_string_wo         = ephemeral.random_password.password.result
  secret_string_wo_version = 1
}

resource "aws_iam_role_policy" "kafka_secrets" {
  name = "rualo-secrets-policy"
  role = aws_iam_role.kafka_ec2_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "AllowKafkaSecretReadRualo"
        Effect   = "Allow"
        Action   = ["secretsmanager:GetSecretValue"]
        Resource = aws_secretsmanager_secret.kafka.arn
      }
    ]
  })
}

output "kafka_secret_arn" {
  value       = aws_secretsmanager_secret.kafka.arn
  description = "ARN of the Kafka cluster secret in Secrets Manager"
}

output "kafka_secret_name" {
  value       = aws_secretsmanager_secret.kafka.name
  description = "Name of the Kafka cluster secret in Secrets Manager"
}


