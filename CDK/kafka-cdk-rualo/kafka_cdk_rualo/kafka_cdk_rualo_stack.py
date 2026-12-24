import aws_cdk as cdk
import aws_cdk.aws_ec2 as ec2
import aws_cdk.aws_iam as iam
from aws_cdk import Stack, Fn
from constructs import Construct
from pathlib import Path

"""
  Apache Kafka cluster on AWS using CloudFormation
"""


class KafkaCdkRualoStack(Stack):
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

        privateNacl = ec2.CfnNetworkAcl(
            self,
            "PrivateNACL",
            vpc_id=vpc.ref,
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
                            "-private-nacl",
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

        publicNacl = ec2.CfnNetworkAcl(
            self,
            "PublicNACL",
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
            security_group_egress=[
                {
                    "ipProtocol": "tcp",
                    "fromPort": 443,
                    "toPort": 443,
                    "cidrIp": "0.0.0.0/0",
                    "description": "for SSM connection",
                },
            ],
            tags=[
                {
                    "key": "Name",
                    "value": "sec-group-rualo",
                },
            ],
        )

        kafkaSelfEgress = ec2.CfnSecurityGroupEgress(
            self,
            "KafkaSelfEgress",
            ip_protocol="tcp",
            group_id=securityGroup.ref,
            destination_security_group_id=securityGroup.ref,
            from_port=9092,
            to_port=9092,
            description="internal kafka communication inbound",
        )

        kafkaSelfIngress = ec2.CfnSecurityGroupIngress(
            self,
            "KafkaSelfIngress",
            ip_protocol="tcp",
            group_id=securityGroup.ref,
            source_security_group_id=securityGroup.ref,
            from_port=9092,
            to_port=9092,
            description="internal kafka communication inbound",
        )

        natGateway0 = ec2.CfnNatGateway(
            self,
            "NATGateway0",
            allocation_id=elasticIp0.attr_allocation_id,
            subnet_id=publicSubnet0.ref,
        )

        privateInboundEphemeralNaclEntry = ec2.CfnNetworkAclEntry(
            self,
            "PrivateInboundEphemeralNACLEntry",
            network_acl_id=privateNacl.ref,
            rule_number=100,
            protocol=6,
            rule_action="allow",
            egress=False,
            cidr_block="0.0.0.0/0",
            port_range={
                "from": 1024,
                "to": 65535,
            },
        )

        privateOutboundHttpnaclEntry = ec2.CfnNetworkAclEntry(
            self,
            "PrivateOutboundHTTPNACLEntry",
            network_acl_id=privateNacl.ref,
            rule_number=100,
            protocol=6,
            egress=True,
            rule_action="allow",
            cidr_block="0.0.0.0/0",
            port_range={
                "from": 443,
                "to": 443,
            },
        )

        privateSubnetNaclAssociation0 = ec2.CfnSubnetNetworkAclAssociation(
            self,
            "PrivateSubnetNACLAssociation0",
            subnet_id=privateSubnet0.ref,
            network_acl_id=privateNacl.ref,
        )

        privateSubnetRouteTableAssociation0 = ec2.CfnSubnetRouteTableAssociation(
            self,
            "PrivateSubnetRouteTableAssociation0",
            subnet_id=privateSubnet0.ref,
            route_table_id=privateRouteTable0.ref,
        )

        publicInboundEphemeralNaclEntry = ec2.CfnNetworkAclEntry(
            self,
            "PublicInboundEphemeralNACLEntry",
            network_acl_id=publicNacl.ref,
            rule_number=110,
            protocol=6,
            rule_action="allow",
            egress=False,
            cidr_block="0.0.0.0/0",
            port_range={
                "from": 1024,
                "to": 65535,
            },
        )

        publicInboundHttpnaclEntry = ec2.CfnNetworkAclEntry(
            self,
            "PublicInboundHTTPNACLEntry",
            network_acl_id=publicNacl.ref,
            rule_number=100,
            protocol=6,
            rule_action="allow",
            egress=False,
            cidr_block=props["privateSubnetCidr"],
            port_range={
                "from": 443,
                "to": 443,
            },
        )

        publicOutboundEphemeralNaclEntry = ec2.CfnNetworkAclEntry(
            self,
            "PublicOutboundEphemeralNACLEntry",
            network_acl_id=publicNacl.ref,
            rule_number=110,
            protocol=6,
            rule_action="allow",
            egress=True,
            cidr_block=props["privateSubnetCidr"],
            port_range={
                "from": 1024,
                "to": 65535,
            },
        )

        publicOutboundHttpnaclEntry = ec2.CfnNetworkAclEntry(
            self,
            "PublicOutboundHTTPNACLEntry",
            network_acl_id=publicNacl.ref,
            rule_number=100,
            protocol=6,
            rule_action="allow",
            egress=True,
            cidr_block="0.0.0.0/0",
            port_range={
                "from": 443,
                "to": 443,
            },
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
            network_acl_id=publicNacl.ref,
        )

        publicSubnetRouteTableAssociation0 = ec2.CfnSubnetRouteTableAssociation(
            self,
            "PublicSubnetRouteTableAssociation0",
            subnet_id=publicSubnet0.ref,
            route_table_id=publicRouteTable.ref,
        )

        privateRouteToInternet0 = ec2.CfnRoute(
            self,
            "PrivateRouteToInternet0",
            route_table_id=privateRouteTable0.ref,
            destination_cidr_block="0.0.0.0/0",
            nat_gateway_id=natGateway0.ref,
        )

        ec2InstanceConsumerRualo = ec2.CfnInstance(
            self,
            "EC2InstanceConsumerRualo",
            instance_type=props["instanceType"],
            image_id=props["latestAmiId"],
            subnet_id=privateSubnet0.ref,
            iam_instance_profile=kafkaInstanceProfile.ref,
            security_group_ids=[
                securityGroup.ref,
            ],
            user_data=Fn.base64(Path(r"..\..\scripts\install-kafka.sh").read_text()),
        )
        ec2InstanceConsumerRualo.add_resource_dependency(publicRoute)
        ec2InstanceConsumerRualo.add_resource_dependency(
            publicSubnetRouteTableAssociation0
        )
        ec2InstanceConsumerRualo.add_resource_dependency(
            privateSubnetRouteTableAssociation0
        )
        ec2InstanceConsumerRualo.add_resource_dependency(publicInboundHttpnaclEntry)
        ec2InstanceConsumerRualo.add_resource_dependency(
            publicInboundEphemeralNaclEntry
        )
        ec2InstanceConsumerRualo.add_resource_dependency(publicOutboundHttpnaclEntry)
        ec2InstanceConsumerRualo.add_resource_dependency(
            publicOutboundEphemeralNaclEntry
        )
        ec2InstanceConsumerRualo.add_resource_dependency(
            privateInboundEphemeralNaclEntry
        )
        ec2InstanceConsumerRualo.add_resource_dependency(privateOutboundHttpnaclEntry)
        ec2InstanceConsumerRualo.add_resource_dependency(publicSubnetNaclAssociation0)
        ec2InstanceConsumerRualo.add_resource_dependency(privateSubnetNaclAssociation0)
        ec2InstanceConsumerRualo.add_resource_dependency(privateRouteToInternet0)
        ec2InstanceConsumerRualo.add_resource_dependency(kafkaSelfIngress)
        ec2InstanceConsumerRualo.add_resource_dependency(kafkaSelfEgress)

        ec2InstanceProducerBrokerRualo = ec2.CfnInstance(
            self,
            "EC2InstanceProducerBrokerRualo",
            instance_type=props["instanceType"],
            image_id=props["latestAmiId"],
            subnet_id=privateSubnet0.ref,
            iam_instance_profile=kafkaInstanceProfile.ref,
            security_group_ids=[
                securityGroup.ref,
            ],
            user_data=Fn.base64(Path(r"..\..\scripts\install-kafka.sh").read_text()),
        )
        ec2InstanceProducerBrokerRualo.add_resource_dependency(publicRoute)
        ec2InstanceProducerBrokerRualo.add_resource_dependency(
            publicSubnetRouteTableAssociation0
        )
        ec2InstanceProducerBrokerRualo.add_resource_dependency(
            privateSubnetRouteTableAssociation0
        )
        ec2InstanceProducerBrokerRualo.add_resource_dependency(
            publicInboundHttpnaclEntry
        )
        ec2InstanceProducerBrokerRualo.add_resource_dependency(
            publicInboundEphemeralNaclEntry
        )
        ec2InstanceProducerBrokerRualo.add_resource_dependency(
            publicOutboundHttpnaclEntry
        )
        ec2InstanceProducerBrokerRualo.add_resource_dependency(
            publicOutboundEphemeralNaclEntry
        )
        ec2InstanceProducerBrokerRualo.add_resource_dependency(
            privateInboundEphemeralNaclEntry
        )
        ec2InstanceProducerBrokerRualo.add_resource_dependency(
            privateOutboundHttpnaclEntry
        )
        ec2InstanceProducerBrokerRualo.add_resource_dependency(
            publicSubnetNaclAssociation0
        )
        ec2InstanceProducerBrokerRualo.add_resource_dependency(
            privateSubnetNaclAssociation0
        )
        ec2InstanceProducerBrokerRualo.add_resource_dependency(privateRouteToInternet0)
        ec2InstanceProducerBrokerRualo.add_resource_dependency(kafkaSelfIngress)
        ec2InstanceProducerBrokerRualo.add_resource_dependency(kafkaSelfEgress)

        # Outputs
        """
      ID of Consumer instance
    """
        self.consumer_id = ec2InstanceConsumerRualo.ref
        cdk.CfnOutput(
            self,
            "CfnOutputConsumerId",
            key="ConsumerId",
            description="ID of Consumer instance",
            value=str(self.consumer_id),
        )

        """
      ID of ProducerBroker instance
    """
        self.broker_id = ec2InstanceProducerBrokerRualo.ref
        cdk.CfnOutput(
            self,
            "CfnOutputBrokerId",
            key="BrokerId",
            description="ID of ProducerBroker instance",
            value=str(self.broker_id),
        )

        self.broker_private_ip = ec2InstanceProducerBrokerRualo.attr_private_ip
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
