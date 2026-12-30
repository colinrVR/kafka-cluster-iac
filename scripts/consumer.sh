#!/bin/bash

exec > >(tee /var/log/user-data.log /dev/console) 2>&1
cat /etc/os-release

# install kafka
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
export BROKER_IP="${broker_ip}"
# save broker ip for future use
echo "$BROKER_IP" > /tmp/broker_ip.txt