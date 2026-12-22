module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "5.19.0"

  name = "kafka-vpc"
  cidr = var.network_cidr

  azs             = ["us-east-1a"]
  private_subnets = [var.private_subnet_cidr]
  public_subnets  = [var.public_subnet_cidr]

  # Network ACL
  private_dedicated_network_acl = true
  private_inbound_acl_rules = [
    {
      rule_number = 100
      rule_action = "allow"
      from_port   = 0
      to_port     = 0
      protocol    = "-1"
      cidr_block  = "0.0.0.0/0"
    },
  ]
  private_outbound_acl_rules = [
    {
      rule_number = 100
      rule_action = "allow"
      from_port   = 0
      to_port     = 0
      protocol    = "-1"
      cidr_block  = "0.0.0.0/0"
    },
  ]

  public_dedicated_network_acl = true
  public_inbound_acl_rules = [
    {
      rule_number = 100
      rule_action = "allow"
      from_port   = 0
      to_port     = 0
      protocol    = "-1"
      cidr_block  = "0.0.0.0/0"
    },
  ]
  public_outbound_acl_rules = [
    {
      rule_number = 100
      rule_action = "allow"
      from_port   = 0
      to_port     = 0
      protocol    = "-1"
      cidr_block  = "0.0.0.0/0"
    },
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
  ingress_rules = {
    https = {
      from_port   = 22
      ip_protocol = "tcp"
      cidr_ipv4   = "0.0.0.0/0"
      description = "SG to allow SSH access via port 22"
    }
  }
  egress_rules = {
    https = {
      ip_protocol = "tcp"
      from_port   = 443
      to_port     = 443
      cidr_ipv4   = "0.0.0.0/0"
    }
  }
}

# IAM role
# module "iam_role" {
#   source                  = "terraform-aws-modules/iam/aws//modules/iam-role"
#   name                    = "KafkaInstanceRole"
#   create_instance_profile = true
#   trust_policy_permissions = {
#     EC2 = {
#       actions = ["sts:AssumeRole"]
#       principals = [{
#         type        = "Service"
#         identifiers = ["ec2.amazonaws.com"]
#       }]
#     }

#     policies = {
#       SSM = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
#     }
#   }
# }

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
    values = ["al2023-ami-2023.*-x86_64"]
  }
}

# variable "ami_id" {
#   description = "latest AMI ID"
#   type        = string
#   default     = "/aws/service/ami-amazon-linux-latest/amzn2-ami-hvm-x86_64-gp2"
# }


# EC2 Instance
resource "aws_instance" "kafka_instance" {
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
}



# Internet Gateway
# resource "aws_internet_gateway" "kafka_igw" {
#   vpc_id = aws_vpc.kafka_vpc.id

#   tags = {
#     Name = "kafka-internet-gateway"
#   }
# }


# Public Subnets
# resource "aws_subnet" "public_subnet" {
#   vpc_id                  = aws_vpc.kafka_vpc.id
#   cidr_block              = var.public_subnet_cidr
#   availability_zone       = "us-east-1a"
#   map_public_ip_on_launch = true

#   tags = {
#     Name = "kafka-public-subnet-a"
#   }
# }

# resource "aws_subnet" "private_subnet" {
#   vpc_id            = aws_vpc.kafka_vpc.id
#   cidr_block        = var.private_subnet_cidr
#   availability_zone = "us-east-1b"

#   tags = {
#     Name = "kafka-public-subnet-b"
#   }
# }

# Internet Gateway
# resource "aws_internet_gateway" "kafka_igw" {
#   vpc_id = aws_vpc.kafka_vpc.id

#   tags = {
#     Name = "kafka-internet-gateway"
#   }
# }


# # Route Table
# resource "aws_route_table" "public_route_table" {
#   vpc_id = aws_vpc.kafka_vpc.id

#   route {
#     cidr_block = "0.0.0.0/0" # destination
#     gateway_id = aws_internet_gateway.kafka_igw.id
#   }

#   tags = {
#     Name = "kafka-public-route-table"
#   }
# }

# # Route Table Association
# resource "aws_route_table_association" "public_subnet_route_table_assoc" {
#   subnet_id      = aws_subnet.public_subnet.id
#   route_table_id = aws_route_table.public_route_table.id
# }


# Security Group


# resource "aws_security_group" "kafka_sg" {
#   name        = "kafka-security-group"
#   description = "SG to allow SSH access via port 22"
#   vpc_id      = aws_vpc.kafka_vpc.id

#   # SSH access
#   ingress {
#     from_port   = 22
#     to_port     = 22
#     protocol    = "tcp"
#     cidr_blocks = ["0.0.0.0/0"]
#   }

#   tags = {
#     Name = "kafka-sg"
#   }
# }

# # Elastic IP
# resource "aws_eip" "elastic_ip" {
#   domain = "vpc"
# }

# # NAT Gateway
# resource "aws_nat_gateway" "nat_gateway" {
#   allocation_id = aws_eip.elastic_ip
#   subnet_id     = aws_subnet.public_subnet.id

#   tags = {
#     Name = "gw NAT"
#   }

#   # To ensure proper ordering, it is recommended to add an explicit dependency
#   # on the Internet Gateway for the VPC.
#   depends_on = [aws_internet_gateway.kafka_igw]
# }

