"""Visitor counter: adds 1 to a number in DynamoDB and returns the new value."""

import json
import os

import boto3

# The table name comes from an environment variable set in the Lambda console,
# so the code doesn't need to change if you rename the table.
TABLE_NAME = os.environ.get("TABLE_NAME", "visitor-count")

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)


def lambda_handler(event, context):
    # Browsers also request extra paths like /favicon.ico (the tab icon).
    # Only count requests to the main address so each visit counts once.
    if event.get("rawPath", "/") != "/":
        return {"statusCode": 404, "body": "Not found"}

    # ADD creates the item and the attribute if they don't exist yet,
    # and increments safely even if two visitors arrive at the same moment.
    response = table.update_item(
        Key={"id": "homepage"},
        UpdateExpression="ADD visits :one",
        ExpressionAttributeValues={":one": 1},
        ReturnValues="UPDATED_NEW",
    )

    visits = int(response["Attributes"]["visits"])

    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"visits": visits}),
    }
