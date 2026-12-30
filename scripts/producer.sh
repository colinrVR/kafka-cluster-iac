#!/bin/bash

exec > >(tee /var/log/user-data.log /dev/console) 2>&1
cat /etc/os-release

echo "hello world"
echo "updating yum"
sudo yum update -y

echo "installing java"
sudo yum install -y java-17-amazon-corretto wget tar

echo "downloading + extracting kafka"
sudo wget -4 --tries=5 https://archive.apache.org/dist/kafka/4.4.0/kafka_2.13-4.4.0.tgz
tar -xzf kafka_2.13-4.4.0.tgz
mkdir kafka
cp -r /kafka_2.13-4.4.0/* kafka/

# get private IP
PRIV_IP=$(hostname -I | awk '{print $1}')

# update broker server.properties
cd /kafka
sed -i "s|listeners=PLAINTEXT://:9092|listeners=PLAINTEXT://0.0.0.0:9092|" config/server.properties
sed -i "/^advertised\.listeners=/s/localhost:9092/${PRIV_IP}:9092/" config/server.properties

KAFKA_CLUSTER_ID="$(bin/kafka-storage.sh random-uuid)"
bin/kafka-storage.sh format --standalone -t $KAFKA_CLUSTER_ID -c config/server.properties

# store secret
SECRET=$(aws secretsmanager get-secret-value --secret-id rualo/credentials-03 --region us-east-1 --query SecretString --output text)

# start kafka server in background
sudo bin/kafka-server-start.sh -daemon config/server.properties

# create kafka topic
bin/kafka-topics.sh --bootstrap-server localhost:9092 --create --topic ${SECRET} --partitions 1 --replication-factor 1

unset SECRET