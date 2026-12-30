# Apache Kafka Cluster
This repo contains an Apache Kafka cluster implementation in 3 languages, per the Associate Accelerator Program Phase 2 Assignment.

# Quickstart

## CloudFormation
1. `aws cloudformation deploy --template-file CFN/template.yaml --stack-name kafka-cfn-rualo --capabilities CAPABILITY_IAM --profile <my-profile>`

## Python CDK
To generate from CloudFormation template:
`cdk migrate --from-path template-for-cdk.yaml --stack-name <stack-name> --language python`
See CDK internal readme for how to generate the CloudFormation template from the CDK code.
1. `cd CDK/kafka-stack-3`
2. `.venv/Scripts/activate.bat`
3. `cdk bootstrap --profile <my-profile>` once per account per region`
4. `cdk diff --profile <my-profile>`
5. `cdk deploy`

remove stack: `cdk destroy --profile <my-profile>`

## Terraform
1. `export AWS_PROFILE=<my-profile>`
2. `terraform init`
3. `terraform fmt -recursive`
4. `terraform validate`
5. `terraform plan`
6. `terraform apply`

`terraform destroy`

# Demo
1. Open a EC2 SSM Session Manager Console terminal session:
2. Execute the following commands (once per fresh installation).
```bash
cd /kafka
# Broker instance: update listeners and advertised.listeners in config/server.properties
# get broker private ip using `hostname -I`
# sudo vi config/server.properties
# listeners=PLAINTEXT://0.0.0.0:9092,CONTROLLER://localhost:9093
# advertised.listeners=PLAINTEXT://<broker-private-ip>:9092,CONTROLLER://localhost:9093

# KAFKA_CLUSTER_ID="$(bin/kafka-storage.sh random-uuid)"
# bin/kafka-storage.sh format --standalone -t $KAFKA_CLUSTER_ID -c config/server.properties

# start server
# sudo bin/kafka-server-start.sh config/server.properties
```
<!-- 3. Open another terminal session. This will be the producer. Create a topic:
`cd /kafka`
`bin/kafka-topics.sh --bootstrap-server localhost:9092 --create --topic <topic-name> --partitions 1 --replication-factor 1` -->

4. verify the topic:
`bin/kafka-topics.sh --bootstrap-server localhost:9092 --describe --topic <topic-name>`

<!-- 5. In the producer terminal:
`bin/kafka-console-producer.sh --bootstrap-server localhost:9092 --topic <topic-name>` -->

6. type some test messages, pressing Enter after each

7. Open another terminal session. This will be the consumer.
`cd /kafka`
`bin/kafka-console-consumer.sh --bootstrap-server <broker-private-ip>:9092 --topic <topic-name> --from-beginning`
8. In the consumer node, save the secret to a variable (see below). Use that as the topic to subscribe to for step 7.
9. In the consumer node, use `$(cut -d '=' -f 2- /tmp/broker_ip.txt)` in place of `<broker-private-ip>` for step 7.

## View Secret
inside an EC2 instance:
`SECRET=$(aws secretsmanager get-secret-value --secret-id rualo/credentials-03 --region us-east-1 --query SecretString --output text)`

view a deleted (pending) secret
`aws secretsmanager list-secrets --include-planned-deletion --profile $AWS_PROFILE --query 'SecretList[].{Name:Name,DeletedDate:DeletedDate}' --output table`

permanently delete a secret
`aws secretsmanager delete-secret --secret-id kafka/credentials --force-delete-without-recovery --profile $AWS_PROFILE`

# Notes

- adding `sudo` allowed the user-data commands to work

- in CloudFormation/CDK, AWS creates a default allow-all outbound rule for security groups.
- in Terraform, the default outbound rule is removed. Thus, one must be defined to allow for SSM access.

# Useful Commands
`aws sts get-caller-identity --profile <profile-name>`

`uvx cfn-lint CFN/template.yaml`

Note: outdated once IAM resources are created
`aws cloudformation deploy --template-file CFN/template.yaml --stack-name ec2-check-1`

`aws cloudformation deploy --template-file CFN/template.yaml --stack-name kafka-cfn --capabilities CAPABILITY_IAM`

`aws ssm describe-instance-information --query "InstanceInformationList[].{InstanceId:InstanceId, Status:PingStatus, OS:PlatformName, Version:PlatformVersion}" --output table`

```bash
    aws ec2 describe-instances --filters "Name=instance-state-name,Values=running" --query 'Reservations[].Instances[].{InstanceId:InstanceId, Profile:IamInstanceProfile.Arn,PrivateIP:PrivateIpAddress,PublicIP:PublicIpAddress,Vpc:VpcId,Subnet:SubnetId,IMDS:MetadataOptions.HttpEndpoint}' --output table
```

generate change set - preview infra changes without applying them
`aws cloudformation deploy --template-file CFN/template.yaml --stack-name kafka-cfn --capabilities CAPABILITY_IAM --no-execute-changeset`

apply change set
`aws cloudformation execute-change-set --change-set-name arn:aws:cloudformation:us
-east-1:909698979753:changeSet/awscli-cloudformation-package-deploy-1797784345/c8c7
3d60-718e-4517-9337-7eaeaec726a4`

`aws ssm describe-instance-information --query 'InstanceInformationList[].{InstanceId:InstanceId,Status:PingStatus,OS:PlatformName}' --output table`

`aws ec2 describe-instances --filters "Name=instance-state-name,Values=running" --query 'Reservations[].Instances[].{ID:InstanceId,Subnet:SubnetId,IAM:IamInstanceProfile.Arn,SG:SecurityGroups[].GroupId,IMDS:MetadataOptions.HttpEndpoint}' --output table`

`aws ssm describe-instance-information --output table`

`aws cloudformation update-stack --help`

```bash
KAFKA_CLUSTER_ID="$(bin/kafka-storage.sh random-uuid)"
bin/kafka-storage.sh format --standalone -t $KAFKA_CLUSTER_ID -c config/server.properties
sudo bin/kafka-server-start.sh config/server.properties

```

find kafka
`sudo find / -type f -name "kafka_2.13-4.4.0.tgz" 2>/dev/null`

verify deployed iam perms
`aws iam list-attached-role-policies --role-name kafka_ec2_role --profile AWSAdministratorAccess-909698979753`

verify IAM instance profile contains correct role
`aws iam get-instance-profile --instance-profile-name KafkaInstanceProfile --profile AWSAdministratorAccess-909698979753 --query 'InstanceProfile.Roles[].RoleName'`

verify trust policy
`aws iam get-role --role-name kafka_ec2_role --profile AWSAdministratorAccess-909698979753 --query 'Role.AssumeRolePolicyDocument'`

verify EC2 instance profile attachment
`aws ec2 describe-instances --instance-ids i-0d59c1cd3449a429b --profile AWSAdministratorAccess-909698979753 --query 'Reservations[0].Instances[0].IamInstanceProfile'`

verify NAT gateway availability
`aws ec2 describe-nat-gateways --profile AWSAdministratorAccess-909698979753 --filter "Name=vpc_id,Values=vpc-07391e9df1b8f4205" --query 'NatGateways[].{ID:NatGatewayId,State:State,Subnet:SubnetId}' --output table`

verify EC2 sec group
`aws ec2 describe-security-groups --group-ids sg-06fad6e3733038e06 --profile AWSAdministratorAccess-909698979753 --query 'SecurityGroups[].{Ingress:ipPermissions,Egress:IpPermissionsEgress}'`

save text value to some new bash var
`HI=$(cut -d '=' -f 2- /tmp/broker_ip.txt)`

# Resources
- https://www.simplilearn.com/tutorials/aws-tutorial/aws-cloudformation
- https://github.com/aws-cloudformation/aws-cloudformation-templates/blob/main/EC2/EC2InstanceWithSecurityGroupSample.yaml
- https://github.com/tonibtech/aws_networking/blob/master/CloudFormation/apache%20http%20server/base-vpc.yaml
- https://medium.com/@shivaedu33/self-hosting-apache-kafka-on-ec2-using-kraft-mode-with-a-domain-ccd65faca3dd
- https://cloudkatha.com/attach-an-iam-role-to-an-ec2-instance-with-cloudformation/
- https://dev.to/sagarlakshmipathy/apache-kafka-on-amazon-linux-ec2-579j
- https://developer.hashicorp.com/terraform/language/manage-sensitive-data/ephemeral