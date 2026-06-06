import json
import os
import boto3
import requests

from detector import detect_people

QUEUE_URL = os.getenv(
    "QUEUE_URL",
    "https://sqs.eu-west-2.amazonaws.com/204303798484/digit"
)

ANALYTICS_URL = os.getenv(
    "ANALYTICS_URL",
    "http://host.docker.internal:8000/analytics"
)

sqs = boto3.client("sqs")
s3 = boto3.client("s3")

print("Digit Worker Started")
print(f"Queue URL: {QUEUE_URL}")
print(f"Analytics URL: {ANALYTICS_URL}")

while True:

    try:
        response = sqs.receive_message(
            QueueUrl=QUEUE_URL,
            MaxNumberOfMessages=1,
            WaitTimeSeconds=10
        )

        messages = response.get("Messages", [])

        if not messages:
            continue

        for msg in messages:

            try:

                body = json.loads(msg["Body"])

                bucket = body["bucket"]
                key = body["image_key"]

                filename = os.path.basename(key)
                local_file = f"/tmp/{filename}"

                print(f"Downloading {key}")

                s3.download_file(
                    bucket,
                    key,
                    local_file
                )

                people_count = detect_people(local_file)

                print(
                    f"People detected: {people_count}"
                )

                # Temporary group estimation
                group_count = max(
                    1,
                    round(people_count / 4)
                )

                # Placeholder until baggage model exists
                baggage_count = 0

                analytics_payload = {
                    "station": "stoke-on-trent",
                    "people_count": people_count,
                    "group_count": group_count,
                    "baggage_count": baggage_count
                }

                print(
                    f"Sending analytics: {analytics_payload}"
                )

                analytics_response = requests.post(
                    ANALYTICS_URL,
                    json=analytics_payload,
                    timeout=10
                )

                print(
                    f"Analytics status: "
                    f"{analytics_response.status_code}"
                )

                try:
                    print(
                        analytics_response.json()
                    )
                except Exception:
                    print(
                        analytics_response.text
                    )

                sqs.delete_message(
                    QueueUrl=QUEUE_URL,
                    ReceiptHandle=msg["ReceiptHandle"]
                )

                print(
                    "Message processed successfully"
                )

            except Exception as e:
                print(
                    f"Error processing message: {e}"
                )

    except Exception as e:
        print(
            f"Worker error: {e}"
        )