module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "5.19.0"

  name = "kafka-vpc-rualo"
  cidr = var.network_cidr

  azs             = ["us-east-1a"]
  private_subnets = [var.private_subnet_cidr]
  public_subnets  = [var.public_subnet_cidr]

  private_subnet_names = ["private-subnet-rualo"]
  public_subnet_names  = ["public-subnet-rualo"]

  # Network ACL
  private_dedicated_network_acl = true
  private_inbound_acl_rules = [
    {
      rule_number = 100
      rule_action = "allow"
      from_port   = 1024
      to_port     = 65535
      protocol    = "tcp"
      cidr_block  = "0.0.0.0/0"
      description = "open ephemeral ports from public subnet"
    },
  ]
  private_outbound_acl_rules = [
    {
      rule_number = 100
      rule_action = "allow"
      from_port   = 443
      to_port     = 443
      protocol    = "tcp"
      cidr_block  = "0.0.0.0/0"
      description = "allow from public subnet from internet"
    },
  ]

  public_dedicated_network_acl = true
  public_inbound_acl_rules = [
    {
      rule_number = 100
      rule_action = "allow"
      from_port   = 1024
      to_port     = 65535
      protocol    = "tcp"
      cidr_block  = "0.0.0.0/0"
      description = "open ephemeral ports from IGW"
    },
    {
      rule_number = 110
      rule_action = "allow"
      from_port   = 443
      to_port     = 443
      protocol    = "tcp"
      cidr_block  = var.private_subnet_cidr
      description = "allow from private subnet"
    }
  ]
  public_outbound_acl_rules = [
    {
      rule_number = 100
      rule_action = "allow"
      from_port   = 443
      to_port     = 443
      protocol    = "tcp"
      cidr_block  = "0.0.0.0/0"
      description = "allow to internet"
    },
    {
      rule_number = 110
      rule_action = "allow"
      from_port   = 1024
      to_port     = 65535
      protocol    = "tcp"
      cidr_block  = var.private_subnet_cidr
      description = "allow to private subnet"
    }
  ]

  # Internet Gateway
  create_igw = true

  # NAT Gateway
  enable_nat_gateway                 = true
  single_nat_gateway                 = true
  one_nat_gateway_per_az             = false
  nat_gateway_destination_cidr_block = "0.0.0.0/0"


}

# Security Group
module "security_group" {
  source = "terraform-aws-modules/security-group/aws"
  name   = "kafka_sg"

  vpc_id = module.vpc.vpc_id

  # https://registry.terraform.io/modules/terraform-aws-modules/security-group/aws/latest#referencing-the-security-group-itself
  ingress_rules = {
    kafka = {
      from_port                    = 9092 # kafka port
      to_port                      = 9092 # kafka port
      ip_protocol                  = "tcp"
      description                  = "internal kafka communication"
      referenced_security_group_id = "self"
    }
  }
  egress_rules = {
    kafka = {
      from_port                    = 9092 # kafka port
      to_port                      = 9092 # kafka port
      ip_protocol                  = "tcp"
      description                  = "internal kafka communication"
      referenced_security_group_id = "self"
    }

    ssm = {
      from_port   = 443
      to_port     = 443
      ip_protocol = "tcp"
      cidr_ipv4   = "0.0.0.0/0"
      description = "for SSM connection"
    }
  }
}

resource "aws_iam_role" "kafka_ec2_role" {
  name = "kafka_ec2_role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Principal = {
        Service = "ec2.amazonaws.com"
      }
      Action = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy_attachment" "kafka_ssm" {
  role       = aws_iam_role.kafka_ec2_role.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

resource "aws_iam_instance_profile" "kafka" {
  name = "KafkaInstanceProfile"
  role = aws_iam_role.kafka_ec2_role.name
}

data "aws_ami" "amzn-linux-2023-ami" {
  most_recent = true
  owners      = ["amazon"]

  filter {
    name   = "name"
    values = ["amzn2-ami-hvm-*-x86_64-gp2"]
  }
}

# EC2 Instance
resource "aws_instance" "producer_broker_cr" {
  ami           = data.aws_ami.amzn-linux-2023-ami.id
  instance_type = var.instance_type

  subnet_id              = module.vpc.private_subnets[0]
  vpc_security_group_ids = [module.security_group.id]

  iam_instance_profile = aws_iam_instance_profile.kafka.name

  user_data_base64 = base64encode(<<-EOF
    #!/bin/bash

    exec > >(tee /var/log/user-data.log /dev/console) 2>&1
    cat /etc/os-release

    echo "hello world"
    echo "updating yum"
    sudo yum update -y
    echo "installing java"
    sudo yum install -y java-17-amazon-corretto wget tar
    echo "downloading + extracting kafka"
    wget https://archive.apache.org/dist/kafka/4.4.0/kafka_2.13-4.4.0.tgz
    tar -xzf kafka_2.13-4.4.0.tgz
    mv kafka_2.13-4.4.0 kafka
  EOF
  )

  depends_on = [module.vpc, module.security_group, aws_iam_role_policy_attachment.kafka_ssm]

  tags = {
    Name = "KafkaProducerBroker-rualo-TF"
  }
}

resource "aws_instance" "consumer_cr" {
  ami           = data.aws_ami.amzn-linux-2023-ami.id
  instance_type = var.instance_type

  subnet_id              = module.vpc.private_subnets[0]
  vpc_security_group_ids = [module.security_group.id]

  iam_instance_profile = aws_iam_instance_profile.kafka.name

  user_data_base64 = base64encode(<<-EOF
    #!/bin/bash

    exec > >(tee /var/log/user-data.log /dev/console) 2>&1
    cat /etc/os-release

    echo "hello world"
    echo "updating yum"
    sudo yum update -y
    echo "installing java"
    sudo yum install -y java-17-amazon-corretto wget tar
    echo "downloading + extracting kafka"
    wget https://archive.apache.org/dist/kafka/4.4.0/kafka_2.13-4.4.0.tgz
    tar -xzf kafka_2.13-4.4.0.tgz
    mv kafka_2.13-4.4.0 kafka
  EOF
  )

  depends_on = [module.vpc, module.security_group, aws_iam_role_policy_attachment.kafka_ssm]

  tags = {
    Name = "KafkaConsumer-rualo-TF"
  }
}
