import os
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# AWS Configuration
AWS_PROFILE = os.getenv('AWS_PROFILE', 'pf_playground')
S3_BUCKET = os.getenv('S3_BUCKET', 'interns-call-recordings')

# Date-based paths
YEAR = "2025"
MONTH = "05"
DAY = "01"
BASE_PATH = f"{YEAR}/{MONTH}/{DAY}/"

# S3 Prefixes
CALLS_PREFIX = f"calls/{BASE_PATH}"
ENGLISH_PREFIX = f"english-calls/{BASE_PATH}"
MIXED_PREFIX = f"mixed-calls/{BASE_PATH}"
TRANSCRIPT_PREFIX = f"transcripts/{BASE_PATH}"

# Whisper Configuration
DEFAULT_MODEL = os.getenv('WHISPER_MODEL', 'large')
SAMPLE_RATE = 16000
N_MELS = 128
FP16 = True