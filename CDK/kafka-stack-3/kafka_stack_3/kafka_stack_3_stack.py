import aws_cdk as cdk
import aws_cdk.aws_ec2 as ec2
import aws_cdk.aws_iam as iam
from aws_cdk import Fn, Stack
from constructs import Construct

"""
  Apache Kafka cluster on AWS using CloudFormation
"""


class KafkaStack3Stack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # Applying default props
        props = {
            "networkCidr": kwargs.get("networkCidr", "10.0.0.0/16"),
            "publicSubnetCidr": kwargs.get("publicSubnetCidr", "10.0.1.0/24"),
            "privateSubnetCidr": kwargs.get("privateSubnetCidr", "10.0.2.0/24"),
            "instanceType": kwargs.get("instanceType", "t3.small"),
            "latestAmiId": cdk.CfnParameter(
                self,
                "LatestAmiId",
                type="AWS::SSM::Parameter::Value<AWS::EC2::Image::Id>",
                default=str(
                    kwargs.get(
                        "latestAmiId",
                        "/aws/service/ami-amazon-linux-latest/amzn2-ami-hvm-x86_64-gp2",
                    )
                ),
            ).value_as_string,
            "vpcName": kwargs.get("vpcName", "VPC Public and Private with NAT"),
        }

        # Resources
        elasticIp0 = ec2.CfnEIP(
            self,
            "ElasticIP0",
            domain="vpc",
        )

        internetGateway = ec2.CfnInternetGateway(
            self,
            "InternetGateway",
            tags=[
                {
                    "key": "Application",
                    "value": self.stack_name,
                },
                {
                    "key": "Network",
                    "value": "Public",
                },
                {
                    "key": "Name",
                    "value": "".join(
                        [
                            props["vpcName"],
                            "-IGW",
                        ]
                    ),
                },
            ],
        )

        kafkaEc2Role = iam.CfnRole(
            self,
            "KafkaEC2Role",
            assume_role_policy_document={
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Effect": "Allow",
                        "Principal": {
                            "Service": "ec2.amazonaws.com",
                        },
                        "Action": "sts:AssumeRole",
                    },
                ],
            },
            managed_policy_arns=[
                "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore",
            ],
        )

        vpc = ec2.CfnVPC(
            self,
            "VPC",
            cidr_block=props["networkCidr"],
            tags=[
                {
                    "key": "Application",
                    "value": self.stack_name,
                },
                {
                    "key": "Network",
                    "value": "Public",
                },
                {
                    "key": "Name",
                    "value": props["vpcName"],
                },
            ],
        )

        internetGatewayAttachment = ec2.CfnVPCGatewayAttachment(
            self,
            "InternetGatewayAttachment",
            vpc_id=vpc.ref,
            internet_gateway_id=internetGateway.ref,
        )

        kafkaInstanceProfile = iam.CfnInstanceProfile(
            self,
            "KafkaInstanceProfile",
            roles=[
                kafkaEc2Role.ref,
            ],
        )

        nacl = ec2.CfnNetworkAcl(
            self,
            "NACL",
            vpc_id=vpc.ref,
            tags=[
                {
                    "key": "Application",
                    "value": self.stack_name,
                },
                {
                    "key": "Network",
                    "value": "Public",
                },
                {
                    "key": "Name",
                    "value": "".join(
                        [
                            props["vpcName"],
                            "-public-nacl",
                        ]
                    ),
                },
            ],
        )

        privateRouteTable0 = ec2.CfnRouteTable(
            self,
            "PrivateRouteTable0",
            vpc_id=vpc.ref,
            tags=[
                {
                    "key": "Name",
                    "value": "".join(
                        [
                            props["vpcName"],
                            "-private-route-table-0",
                        ]
                    ),
                },
            ],
        )

        privateSubnet0 = ec2.CfnSubnet(
            self,
            "PrivateSubnet0",
            vpc_id=vpc.ref,
            availability_zone=cdk.Fn.select(0, cdk.Fn.get_azs(None)),
            cidr_block=props["privateSubnetCidr"],
            tags=[
                {
                    "key": "Application",
                    "value": self.stack_name,
                },
                {
                    "key": "Network",
                    "value": "Private",
                },
                {
                    "key": "Name",
                    "value": "".join(
                        [
                            props["vpcName"],
                            "-private-",
                            cdk.Fn.select(0, cdk.Fn.get_azs(None)),
                        ]
                    ),
                },
            ],
        )

        publicRouteTable = ec2.CfnRouteTable(
            self,
            "PublicRouteTable",
            vpc_id=vpc.ref,
            tags=[
                {
                    "key": "Application",
                    "value": self.stack_name,
                },
                {
                    "key": "Network",
                    "value": "Public",
                },
                {
                    "key": "Name",
                    "value": "".join(
                        [
                            props["vpcName"],
                            "-public-route-table",
                        ]
                    ),
                },
            ],
        )

        publicSubnet0 = ec2.CfnSubnet(
            self,
            "PublicSubnet0",
            vpc_id=vpc.ref,
            availability_zone=cdk.Fn.select(0, cdk.Fn.get_azs(None)),
            cidr_block=props["publicSubnetCidr"],
            map_public_ip_on_launch=True,
            tags=[
                {
                    "key": "Application",
                    "value": self.stack_name,
                },
                {
                    "key": "Network",
                    "value": "Public",
                },
                {
                    "key": "Name",
                    "value": "".join(
                        [
                            props["vpcName"],
                            "-public-",
                            cdk.Fn.select(0, cdk.Fn.get_azs(None)),
                        ]
                    ),
                },
            ],
        )

        securityGroup = ec2.CfnSecurityGroup(
            self,
            "SecurityGroup",
            vpc_id=vpc.ref,
            group_description="SG to allow SSH access via port 22",
            security_group_ingress=[
                {
                    "ipProtocol": "tcp",
                    "fromPort": 22,
                    "toPort": 22,
                    "cidrIp": "0.0.0.0/0",
                },
            ],
            tags=[
                {
                    "key": "Name",
                    "value": "SSH-SG",
                },
            ],
        )

        inboundHttpnaclEntry = ec2.CfnNetworkAclEntry(
            self,
            "InboundHTTPNACLEntry",
            network_acl_id=nacl.ref,
            rule_number=100,
            protocol=-1,
            rule_action="allow",
            cidr_block="0.0.0.0/0",
        )

        natGateway0 = ec2.CfnNatGateway(
            self,
            "NATGateway0",
            allocation_id=elasticIp0.attr_allocation_id,
            subnet_id=publicSubnet0.ref,
        )

        outboundNaclEntry = ec2.CfnNetworkAclEntry(
            self,
            "OutboundNACLEntry",
            network_acl_id=nacl.ref,
            rule_number=100,
            protocol=-1,
            egress=True,
            rule_action="allow",
            cidr_block="0.0.0.0/0",
        )

        privateSubnetNaclAssociation0 = ec2.CfnSubnetNetworkAclAssociation(
            self,
            "PrivateSubnetNACLAssociation0",
            subnet_id=privateSubnet0.ref,
            network_acl_id=nacl.ref,
        )

        privateSubnetRouteTableAssociation0 = ec2.CfnSubnetRouteTableAssociation(
            self,
            "PrivateSubnetRouteTableAssociation0",
            subnet_id=privateSubnet0.ref,
            route_table_id=privateRouteTable0.ref,
        )

        publicRoute = ec2.CfnRoute(
            self,
            "PublicRoute",
            route_table_id=publicRouteTable.ref,
            destination_cidr_block="0.0.0.0/0",
            gateway_id=internetGateway.ref,
        )
        publicRoute.add_resource_dependency(internetGatewayAttachment)

        publicSubnetNaclAssociation0 = ec2.CfnSubnetNetworkAclAssociation(
            self,
            "PublicSubnetNACLAssociation0",
            subnet_id=publicSubnet0.ref,
            network_acl_id=nacl.ref,
        )

        publicSubnetRouteTableAssociation0 = ec2.CfnSubnetRouteTableAssociation(
            self,
            "PublicSubnetRouteTableAssociation0",
            subnet_id=publicSubnet0.ref,
            route_table_id=publicRouteTable.ref,
        )

        # user data script
        user_data_script = Fn.base64("""
          #!/bin/bash
          exec > /var/log/user-data.log 2>&1
          echo "hello world"
          echo "updating yum"
          sudo yum update -y
          echo "installing java"
          sudo yum install -y java-17-amazon-corretto wget tar
          echo "downloading + extracting kafka"
          sudo wget https://archive.apache.org/dist/kafka/4.4.0/kafka_2.13-4.4.0.tgz
          tar -xzf kafka_2.13-4.4.0.tgz
          mkdir kafka
          cp -r /kafka_2.13-4.4.0/* kafka/
        """)

        ec2InstanceBroker = ec2.CfnInstance(
            self,
            "EC2InstanceBroker",
            instance_type=props["instanceType"],
            image_id=props["latestAmiId"],
            subnet_id=privateSubnet0.ref,
            iam_instance_profile=kafkaInstanceProfile.ref,
            security_group_ids=[
                securityGroup.ref,
            ],
            user_data=user_data_script,
        )
        privateRouteToInternet0 = ec2.CfnRoute(
            self,
            "PrivateRouteToInternet0",
            route_table_id=privateRouteTable0.ref,
            destination_cidr_block="0.0.0.0/0",
            nat_gateway_id=natGateway0.ref,
        )

        ec2InstanceBroker.add_resource_dependency(publicRoute)
        ec2InstanceBroker.add_resource_dependency(publicSubnetRouteTableAssociation0)
        ec2InstanceBroker.add_resource_dependency(privateSubnetRouteTableAssociation0)
        ec2InstanceBroker.add_resource_dependency(inboundHttpnaclEntry)
        ec2InstanceBroker.add_resource_dependency(outboundNaclEntry)
        ec2InstanceBroker.add_resource_dependency(publicSubnetNaclAssociation0)
        ec2InstanceBroker.add_resource_dependency(privateSubnetNaclAssociation0)
        ec2InstanceBroker.add_resource_dependency(privateRouteToInternet0)

        # Outputs
        """
      ID of Consumer instance
    """
        self.broker_id = ec2InstanceBroker.ref
        cdk.CfnOutput(
            self,
            "CfnOutputBrokerId",
            key="BrokerId",
            description="ID of Consumer instance",
            value=str(self.broker_id),
        )

        self.broker_private_ip = ec2InstanceBroker.attr_private_ip
        cdk.CfnOutput(
            self,
            "CfnOutputBrokerPrivateIp",
            key="BrokerPrivateIp",
            value=str(self.broker_private_ip),
        )

        """
      VPCId of VPC
    """
        self.vpc_id = vpc.ref
        cdk.CfnOutput(
            self,
            "CfnOutputVPCId",
            key="VPCId",
            description="VPCId of VPC",
            export_name=f"""{self.region}-{self.stack_name}-VPC""",
            value=str(self.vpc_id),
        )

        """
      SubnetId of public subnet 0
    """
        self.public_subnet0 = publicSubnet0.ref
        cdk.CfnOutput(
            self,
            "CfnOutputPublicSubnet0",
            key="PublicSubnet0",
            description="SubnetId of public subnet 0",
            export_name=f"""{self.region}-{self.stack_name}-PublicSubnet0""",
            value=str(self.public_subnet0),
        )

        """
      SubnetId of private subnet 0
    """
        self.private_subnet0 = privateSubnet0.ref
        cdk.CfnOutput(
            self,
            "CfnOutputPrivateSubnet0",
            key="PrivateSubnet0",
            description="SubnetId of private subnet 0",
            export_name=f"""{self.region}-{self.stack_name}-PrivateSubnet0""",
            value=str(self.private_subnet0),
        )
