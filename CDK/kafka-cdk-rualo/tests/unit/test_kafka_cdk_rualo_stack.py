import aws_cdk as core
from aws_cdk import assertions

from kafka_cdk_rualo.kafka_cdk_rualo_stack import KafkaCdkRualoStack


# example tests. To run these tests, uncomment this file along with the example
# resource in kafka_cdk_rualo/kafka_cdk_rualo_stack.py
def test_sqs_queue_created():
    app = core.App()
    stack = KafkaCdkRualoStack(app, "kafka-cdk-rualo")
    template = assertions.Template.from_stack(stack)


#     template.has_resource_properties("AWS::SQS::Queue", {
#         "VisibilityTimeout": 300
#     })
