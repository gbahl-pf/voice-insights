import os
import boto3
import tempfile
import whisper
from typing import List, Optional, Dict, Any
from config import AWS_PROFILE, SAMPLE_RATE, N_MELS, FP16

class S3Utils:
    def __init__(self, bucket: str, aws_profile: str = AWS_PROFILE):
        """Initialize S3 utilities with bucket and profile."""
        boto3.setup_default_session(profile_name=aws_profile)
        self.s3 = boto3.client('s3')
        self.bucket = bucket

    def list_s3_objects(self, prefix: str, suffix: str = ".mp3") -> List[str]:
        """List objects in S3 with given prefix and suffix."""
        paginator = self.s3.get_paginator("list_objects_v2")
        seen = set()
        keys = []
        
        print(f"\n🔍 Searching for files in: {prefix}")
        
        try:
            # Simple listing
            response = self.s3.list_objects_v2(Bucket=self.bucket, Prefix=prefix)
            mp3_files = [obj["Key"] for obj in response.get("Contents", []) 
                         if obj["Key"].endswith(suffix)]
            print(f"Total {suffix} files found: {len(mp3_files)}")
            
            # Deduplication based on filename only
            for key in mp3_files:
                filename = os.path.basename(key)
                if filename not in seen:
                    seen.add(filename)
                    keys.append(key)
            
            print(f"Found {len(keys)} unique files")
            if keys:
                print("First few files:")
                for key in sorted(keys)[:5]:
                    print(f"- {key}")
                    
            return sorted(keys)
            
        except Exception as e:
            print(f"Error listing objects: {e}")
            return []

    def download_file(self, key: str, suffix: str = ".mp3") -> str:
        """Download a file from S3 to a temporary file."""
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp_file:
            self.s3.download_fileobj(self.bucket, key, tmp_file)
            return tmp_file.name

    def upload_file(self, local_path: str, s3_key: str) -> None:
        """Upload a local file to S3."""
        self.s3.upload_file(local_path, self.bucket, s3_key)

    def move_object(self, source_key: str, target_prefix: str) -> None:
        """Move an object from one S3 location to another."""
        filename = source_key.split("/")[-1]
        target_key = f"{target_prefix}{filename}"

        self.s3.copy_object(
            Bucket=self.bucket,
            CopySource={'Bucket': self.bucket, 'Key': source_key},
            Key=target_key
        )
        self.s3.delete_object(Bucket=self.bucket, Key=source_key)

    def check_exists(self, key: str) -> bool:
        """Check if an object exists in S3."""
        try:
            self.s3.head_object(Bucket=self.bucket, Key=key)
            return True
        except self.s3.exceptions.ClientError as e:
            return e.response['Error']['Code'] != "404"

class WhisperUtils:
    def __init__(self, model_name: str = "large"):
        """Initialize Whisper utilities with model name."""
        self.model = whisper.load_model(model_name)
        self.use_fp16 = FP16 and self.model.device.type == "cuda"
        self.sample_rate = SAMPLE_RATE
        self.n_mels = N_MELS

    def detect_language(self, audio_path: str) -> Optional[str]:
        """Detect language of an audio file."""
        try:
            audio = whisper.load_audio(audio_path)
            audio = whisper.pad_or_trim(audio)

            mel = whisper.log_mel_spectrogram(
                audio,
                n_mels=self.n_mels,
                padding=self.n_mels
            ).to(self.model.device)

            _, probs = self.model.detect_language(mel)
            return max(probs, key=probs.get)
        except Exception as e:
            print(f"Error detecting language: {e}")
            return None

    def transcribe_audio(self, audio_path: str) -> Dict[str, Any]:
        """Transcribe an audio file."""
        try:
            result = self.model.transcribe(
                audio_path,
                language="en",
                fp16=self.use_fp16
            )
            return result
        except Exception as e:
            print(f"Error transcribing audio: {e}")
            return {}