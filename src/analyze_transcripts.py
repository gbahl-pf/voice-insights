import boto3
from botocore.config import Config  
import json
import os
from typing import Tuple
from botocore.exceptions import ClientError
from utils import S3Utils
from config import S3_BUCKET, TRANSCRIPT_PREFIX, AWS_PROFILE

MODEL_ID = "anthropic.claude-3-sonnet-20240229-v1:0"
INFERENCE_PROFILE_ARN = "arn:aws:bedrock:ap-southeast-1:920173551666:inference-profile/apac.anthropic.claude-3-sonnet-20240229-v1:0"
BEDROCK_REGION = "ap-southeast-1"
DDB_TABLE = "call_analysis_results"

class TranscriptAnalyzer:
    def __init__(self):
        """Initialize Bedrock, DynamoDB and S3 clients"""
        session = boto3.Session(profile_name=AWS_PROFILE)
        
        # Initialize Bedrock runtime with config
        config = Config(
            retries = dict(
                max_attempts = 3,
                mode = 'standard'
            )
        )
        
        self.bedrock = session.client(
            "bedrock-runtime", 
            region_name=BEDROCK_REGION,
            config=config
        )
        
        # Initialize DynamoDB
        self.dynamodb = session.resource("dynamodb", region_name=BEDROCK_REGION)
        self.table = self._ensure_table()
        
        # Initialize S3 utils
        self.s3_utils = S3Utils(bucket=S3_BUCKET)

    def _ensure_table(self):
        """Create DynamoDB table if it doesn't exist"""
        try:
            existing_tables = self.dynamodb.meta.client.list_tables()["TableNames"]
            if DDB_TABLE not in existing_tables:
                table = self.dynamodb.create_table(
                    TableName=DDB_TABLE,
                    KeySchema=[{"AttributeName": "filename", "KeyType": "HASH"}],
                    AttributeDefinitions=[{"AttributeName": "filename", "AttributeType": "S"}],
                    ProvisionedThroughput={"ReadCapacityUnits": 5, "WriteCapacityUnits": 5},
                )
                table.wait_until_exists()
                print(f"Created new DynamoDB table: {DDB_TABLE}")
            return self.dynamodb.Table(DDB_TABLE)
        except ClientError as e:
            print(f"Error with DynamoDB table: {e}")
            raise

    def invoke_llm(self, prompt: str) -> str:
        """Invoke Claude via Bedrock"""
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 1000,
            "temperature": 0.0,
            "messages": [
                {
                    "role": "user",
                    "content": [{"type": "text", "text": prompt}],
                }
            ],
        }

        try:
            response = self.bedrock.invoke_model(
                modelId=INFERENCE_PROFILE_ARN,
                body=json.dumps(body).encode("utf-8"),
                contentType="application/json",
                accept="application/json"
            )
            response_body = json.loads(response["body"].read())
            return response_body["content"][0]["text"].strip()
        except Exception as e:
            print(f"Error invoking Claude: {e}")
            raise

    def analyze_transcript(self, transcript_text: str) -> Tuple[bool, str]:
        """Analyze transcript using Claude"""
        prompt = f"""Please analyze this real estate call transcript and provide two specific pieces of information:

1) property_available — Is the property mentioned as available for sale or rent? (true/false)
2) next_steps — The explicit next actions discussed during the call, focusing on meetings, property viewings, follow-ups such as Whatsapp, document requests, or other agreed actions. Use short, clear sentences. Do not guess; only include what is clearly stated.
3) home seeker sentiment - Is the home seeker positive, negative, or neutral about the property? (positive/negative/neutral)
4) agent behavior - How does the agent behave during the call? (friendly/neutral/unfriendly)

If no next steps are mentioned, return "None".

Transcript:
{transcript_text}

Provide your response in JSON format with two fields:
- property_available (boolean)
- next_steps (string)
- home_seeker_sentiment (string)
- agent_behavior (string)
"""
        try:
            response_text = self.invoke_llm(prompt)
            parsed_response = json.loads(response_text)
            return (
                bool(parsed_response["property_available"]),
                str(parsed_response["next_steps"]),
            )
        except Exception as e:
            print(f"Error analyzing transcript: {e}")
            return False, "Error analyzing transcript"

    def process_all_transcripts(self):
        """Process all transcripts in S3 bucket"""
        print("🔍 Starting transcript analysis...")
        
        transcript_files = self.s3_utils.list_s3_objects(TRANSCRIPT_PREFIX, ".json")
        if not transcript_files:
            print("No transcripts found.")
            return

        for idx, transcript_key in enumerate(transcript_files, 1):
            print(f"\nProcessing transcript {idx}/{len(transcript_files)}: {transcript_key}")
            
            # Add this block to show full path for first file only
            if idx == 1:
                print(f"\n📁 First file full S3 path: s3://{self.s3_utils.bucket}/{transcript_key}\n")
            
            try:
                # Download and read transcript
                local_file = self.s3_utils.download_file(transcript_key, ".json")
                with open(local_file, "r") as f:
                    transcript_data = json.load(f)

                text = transcript_data.get("transcription", "")
                if not text:
                    raise ValueError("Missing transcription in JSON")

                # Analyze and store results
                property_available, next_steps = self.analyze_transcript(text)
                filename = os.path.basename(transcript_key)
                
                self.table.put_item(
                    Item={
                        "filename": filename,
                        "property_available": property_available,
                        "next_steps": next_steps,
                    }
                )

                print(f"✅ Analyzed {filename}")
                print(f"Property Available: {property_available}")
                print(f"Next Steps: {next_steps}")

            except Exception as e:
                print(f"❌ Error processing {transcript_key}: {e}")
            finally:
                if "local_file" in locals() and os.path.exists(local_file):
                    os.remove(local_file)

def main():
    analyzer = TranscriptAnalyzer()
    analyzer.process_all_transcripts()

if __name__ == "__main__":
    main()