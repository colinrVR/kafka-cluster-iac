variable "instance_name" {
  description = "Value of the EC2 instance's Name tag."
  type        = string
  default     = "kafka-cr"
}

variable "instance_type" {
  description = "The EC2 instance's type."
  type        = string
  default     = "t3.small"
}

variable "network_cidr" {
  description = "CIDR of new VPC"
  type        = string
  default     = "10.0.0.0/16"
}
variable "public_subnet_cidr" {
  description = "CIDR of the new public subnet within this VPC"
  type        = string
  default     = "10.0.1.0/24"
}
variable "private_subnet_cidr" {
  description = "CIDR of the new private subnet within this VPC"
  type        = string
  default     = "10.0.2.0/24"
}

variable "vpc_name" {
  description = "name of VPC being created"
  type        = string
  default     = "VPC Public and Private with NAT"
}

variable "ami_id" {
  description = "latest AMI ID"
  type        = string
  default     = "/aws/service/ami-amazon-linux-latest/amzn2-ami-hvm-x86_64-gp2"
}
