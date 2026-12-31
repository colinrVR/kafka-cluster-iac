## CodePipeline Policy

data "aws_iam_policy_document" "codepipeline_role" {
  statement {
    effect = "Allow"

    principals {
      type        = "Service"
      identifiers = ["codepipeline.amazonaws.com"]
    }

    actions = ["sts:AssumeRole"]
  }
}

resource "aws_iam_role" "codepipeline_role" {
  name               = "codepipeline-role"
  assume_role_policy = data.aws_iam_policy_document.codepipeline_role.json
}

data "aws_iam_policy_document" "codepipeline_policy" {
  statement {
    effect = "Allow"
    sid    = "AllowS3Access"

    actions = [

      # allow S3 bucket access
      "s3:GetBucketVersioning",
      "s3:GetBucketAcl",
      "s3:GetBucketLocation",

      # allow S3 object access
      "s3:PutObject",
      "s3:PutObjectAcl",
      "s3:GetObject",
      "s3:GetObjectVersion",
      "s3:PutObjectTagging",
      "s3:GetObjectTagging",
      "s3:GetObjectVersionTagging"
    ]

    resources = [
      aws_s3_bucket.codepipeline_bucket.arn,
      "${aws_s3_bucket.codepipeline_bucket.arn}/*"
    ]
  }

  statement {
    sid       = "AllowCodeStarUseConnection"
    effect    = "Allow"
    actions   = ["codestar-connections:UseConnection"]
    resources = [var.codeconnection_arn]
  }

  statement {
    sid    = "AllowCodeBuildUse"
    effect = "Allow"

    actions = [
      "codebuild:BatchGetBuilds",
      "codebuild:StartBuild",
    ]

    resources = [aws_codebuild_project.codeBuild.arn, aws_codebuild_project.codeDeploy.arn]
  }
}

resource "aws_iam_role_policy" "codepipeline_policy" {
  name   = "codepipeline_policy"
  role   = aws_iam_role.codepipeline_role.id
  policy = data.aws_iam_policy_document.codepipeline_policy.json
}

## CodeBuild Policy

data "aws_iam_policy_document" "codebuild_role" {
  statement {
    effect = "Allow"

    principals {
      type        = "Service"
      identifiers = ["codebuild.amazonaws.com"]
    }

    actions = ["sts:AssumeRole"]
  }
}

resource "aws_iam_role" "codebuild_role" {
  name               = "codebuild-role"
  assume_role_policy = data.aws_iam_policy_document.codebuild_role.json
}

data "aws_iam_policy_document" "codebuild_policy" {

  # CloudWatch policies
  statement {
    effect = "Allow"
    sid    = "CloudWatchLogsPolicy"

    actions = [
      "logs:CreateLogGroup",
      "logs:CreateLogStream",
      "logs:PutLogEvents"
    ]

    resources = ["*"]
  }

  # S3 policies
  statement {
    sid    = "S3GetObjectPolicy"
    effect = "Allow"
    actions = [
      "s3:GetObject",
      "s3:GetObjectVersion"
    ]
    resources = ["${aws_s3_bucket.codepipeline_bucket.arn}/*"]
  }
  statement {
    sid    = "S3PutObjectPolicy"
    effect = "Allow"
    actions = [
      "s3:PutObject"
    ]
    resources = ["${aws_s3_bucket.codepipeline_bucket.arn}/*"]
  }
  statement {
    sid    = "S3BucketIdentity"
    effect = "Allow"
    actions = [
      "s3:GetBucketAcl",
      "s3:GetBucketLocation"
    ]
    resources = [aws_s3_bucket.codepipeline_bucket.arn]
  }

  # codebuild build stage needs kafka-infrastructure read perms
  # codebuild deploy stage needs kafka-infrastructure read/write perms
  # ec2 describe*, run/terminate instances, create/delete tags, create/delete sec groups...
  # iam create/delete/get role, attach/detach role policy, create/get/delete instance profile...
  # iam passrole
  # secretsmanager create/describe/delete secret, put/get secret value...
  # ...
  statement {
    effect    = "Allow"
    actions   = ["iam:*", "ec2:*", "secretsmanager:*"]
    resources = ["*"]
  }
}

resource "aws_iam_role_policy" "codebuild_policy" {
  name   = "codebuild_policy"
  role   = aws_iam_role.codebuild_role.id
  policy = data.aws_iam_policy_document.codebuild_policy.json
}
