#!/bin/bash

exec > >(tee /var/log/user-data.log /dev/console) 2>&1
cat /etc/os-release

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