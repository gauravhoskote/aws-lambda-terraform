#Starting a notebook instance
import boto3
from langchain_core.pydantic_v1 import BaseModel as bm, Field
from botocore.exceptions import ClientError
import json
from langchain_aws import ChatBedrockConverse
from typing import Callable, List


logger = logging.getLogger()
logger.setLevel("INFO")

SECRET_NAME = 'dfs/nonprod/qdrant/api'


class QAPair(bm):
    """
    Represents a question-answer pair extracted from a conversation or transcript. 
    """
    question: str = Field(description='The specific inquiry or prompt extracted from the transcript, representing what was asked by one of the participants.')
    answer: str = Field(description='The response given to the question, based on the conversation in the transcript.')


class QAPairList(bm):
    """
    A container class that holds a list of generic question-answer pairs extracted from a call transcript,
    where the questions are asked by the student and the answers are provided by the counselor.
    This structure is useful for capturing common or broadly relevant inquiries and responses,
    while excluding personal or student-specific details.
    """
    context: str = Field(
        description='The full conversation or transcript context from the call, providing background for the extracted QA pairs. '
                    'This context applies to the entire call, not just individual questions.'
    )
    qa_pair_list: List[QAPair] = Field(
        description='A list of QAPair objects, each representing a generic question asked by the student and answered by the counselor. Excludes any question-answer pairs that pertain specifically to the student’s personal background, such as "Where did you finish your education?".'
    )

def get_secret_credentials(secret_name: str) -> dict:
    """
    It will get the secret values from AWS Secret Manager with the given Secret name in the us-east-1 region.

    Parameters:
        secret_name: secret name in the AWS Secret Manager (us-east-1 region).
    Returns:
        Return the dict values from the Given Secret Name else returns None.
    """
    session = boto3.session.Session()
    client = session.client(service_name="secretsmanager", region_name="us-east-1")
    try:
        get_secret_value_response = client.get_secret_value(SecretId=secret_name)
    except ClientError as error:
        if error.response["Error"]["Code"] == "ResourceNotFoundException":
            raise error
        elif error.response["Error"]["Code"] == "InvalidRequestException":
            raise error
        else:
            raise error
    if "SecretString" in get_secret_value_response:
        secret = get_secret_value_response["SecretString"]
        return json.loads(secret)
    else:
        print("Error: No secret value in given input")
        return None

def object_to_dict(obj: object) -> dict:
    if isinstance(obj, dict):
        return {k: object_to_dict(v) for k, v in obj.items()}
    elif hasattr(obj, "__dict__"):  # If object has __dict__, process it
        return {k: object_to_dict(v) for k, v in obj.__dict__.items()}
    elif isinstance(obj, list):  # Handle lists of objects
        return [object_to_dict(i) for i in obj]
    else:
        return obj  # Base case: return value directly if not an object

def create_conversation_grouped(transcripts):
    conversation = []
    current_channel = None
    current_texts = []

    for entry in transcripts:
        channel = entry['channel_label'].replace('ch_', 'channel_')
        text = entry['transcript'].strip()
        
        if channel != current_channel:
            # Save the previous block if exists
            if current_channel is not None:
                conversation.append(f"<{current_channel}>{' '.join(current_texts)}</{current_channel}>")
            # Start a new block
            current_channel = channel
            current_texts = [text]
        else:
            # Same channel, keep adding
            current_texts.append(text)

    # Save the last block
    if current_channel is not None and current_texts:
        conversation.append(f"<{current_channel}>{' '.join(current_texts)}</{current_channel}>")

    return ' '.join(conversation)

def lambda_handler(event, context):
    qdrant_credentials = get_secret_credentials(SECRET_NAME)
    llm = ChatBedrockConverse(
                        model="anthropic.claude-3-5-sonnet-20240620-v1:0",
                        temperature=0,
                        max_tokens=None,
                        region_name='us-east-1'
                    )

    structured_llm = llm.with_structured_output(QAPairList, include_raw=True)
    for record in event['Records']:
        bucket = record['s3']['bucket']['name']
        key = record['s3']['object']['key']

        print(f"Processing file: s3://{bucket}/{key}")

        # Get the object from S3
        response = s3_client.get_object(Bucket=bucket, Key=key)
        content = response['Body'].read().decode('utf-8')
        try:
            json_data = json.loads(content)
            print("Parsed JSON content:")
            print(json.dumps(json_data, indent=2))
            transcripts = json_data.get('results').get('audio_segments')
            conversation = create_conversation_grouped(transcripts=transcripts)
            response = structured_llm.invoke(f""" 
                                            Refer to the conversation below between consellor and student:
                                            
                                            {conversation}

                                            Give me the important highlights of this conversation in QAPairList format that can be used for the knowledge base.
                                            In places where you don't have an explicit question being asked. create one to represent the information given by the 
                                            Academic counsellor. Keep the questions concise and to the point.
                                        """)
            qa_list = object_to_dict(response.get('parsed').qa_pair_list)
            # Append metadata
            for qa in qa_list:
                    qa['metadata'] = metadata
        except json.JSONDecodeError as e:
            print(f"Error decoding JSON: {e}")


    return 0