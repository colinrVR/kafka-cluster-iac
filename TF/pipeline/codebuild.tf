resource "aws_codebuild_project" "codeBuild" {
  name          = "kafka-cluster-iac-Build"
  description   = "Pipeline Build stage"
  build_timeout = 5
  service_role  = aws_iam_role.codebuild_role.arn





  artifacts {
    type = "CODEPIPELINE"
  }
  environment {
    compute_type                = "BUILD_GENERAL1_SMALL"
    image                       = "hashicorp/terraform:latest"
    type                        = "LINUX_CONTAINER"
    image_pull_credentials_type = "CODEBUILD"

    environment_variable {
      name  = "AWS_DEFAULT_REGION"
      value = "us-east-1"
    }

  }
  source {
    type      = "CODEPIPELINE"
    buildspec = "TF/pipeline/buildspecs/buildspec.yaml"
  }
}


resource "aws_codebuild_project" "codeDeploy" {
  name          = "kafka-cluster-iac-Deploy"
  description   = "Pipeline Deploy stage"
  build_timeout = 5
  service_role  = aws_iam_role.codebuild_role.arn





  artifacts {
    type = "CODEPIPELINE"
  }
  environment {
    compute_type                = "BUILD_GENERAL1_SMALL"
    image                       = "hashicorp/terraform:latest"
    type                        = "LINUX_CONTAINER"
    image_pull_credentials_type = "CODEBUILD"

    environment_variable {
      name  = "AWS_DEFAULT_REGION"
      value = "us-east-1"
    }

  }
  source {
    type      = "CODEPIPELINE"
    buildspec = "TF/pipeline/buildspecs/buildspec-deploy.yaml"
  }
}

resource "aws_s3_bucket" "terraform-state" {
  bucket = "rualo-kafka-terraform-state"
}

