import os
from utils import S3Utils, WhisperUtils
from config import (
    S3_BUCKET, CALLS_PREFIX, ENGLISH_PREFIX, 
    TRANSCRIPT_PREFIX, DEFAULT_MODEL
)

def test_connections():
    """Test AWS and Whisper setup without processing files."""
    print("\n🔍 Testing AWS Connection...")
    try:
        s3_utils = S3Utils(bucket=S3_BUCKET)
        # Test S3 access by listing one file
        response = s3_utils.s3.list_objects_v2(
            Bucket=S3_BUCKET, 
            Prefix=CALLS_PREFIX,
            MaxKeys=1
        )
        if response.get('Contents'):
            print("✅ AWS Connection successful!")
        else:
            print("⚠️  No files found in bucket, but connection works")
    except Exception as e:
        print(f"❌ AWS Connection failed: {e}")

    print("\n🔍 Testing Whisper Setup...")
    try:
        whisper_utils = WhisperUtils(model_name="large")  # Using base model for quick test
        print("✅ Whisper model loaded successfully!")
        print(f"Model device: {whisper_utils.model.device}")
    except Exception as e:
        print(f"❌ Whisper setup failed: {e}")

def verify_outputs():
    """Verify existing language detection and transcription outputs."""
    print("\n🔍 Starting verification...")
    s3_utils = S3Utils(bucket=S3_BUCKET)
    whisper_utils = WhisperUtils(model_name="large")  # Using base model for quick check
    
    # Check English files
    english_files = s3_utils.list_s3_objects(ENGLISH_PREFIX, ".mp3")
    print(f"\nFound {len(english_files)} files in English folder")
    
    # Check transcripts
    transcript_files = s3_utils.list_s3_objects(TRANSCRIPT_PREFIX, ".json")
    print(f"Found {len(transcript_files)} transcript files")
    
    # Verify a sample file
    if english_files:
        sample_file = english_files[0]
        print(f"\n📝 Verifying sample file: {os.path.basename(sample_file)}")
        
        try:
            # Download and check language
            local_audio = s3_utils.download_file(sample_file)
            detected_lang = whisper_utils.detect_language(local_audio)
            print(f"Language detection check: {'✅ English' if detected_lang == 'en' else '❌ Not English'}")
            
            # Check if transcript exists
            transcript_key = f"{TRANSCRIPT_PREFIX}{os.path.splitext(os.path.basename(sample_file))[0]}.json"
            if s3_utils.check_exists(transcript_key):
                print("✅ Transcript exists")
            else:
                print("❌ Transcript missing")
                
        except Exception as e:
            print(f"❌ Error during verification: {e}")
        finally:
            if 'local_audio' in locals() and os.path.exists(local_audio):
                os.remove(local_audio)
    
    print("\n📊 Summary:")
    print(f"- English files: {len(english_files)}")
    print(f"- Transcripts: {len(transcript_files)}")
    print(f"- Coverage: {(len(transcript_files)/len(english_files)*100 if english_files else 0):.1f}%")

if __name__ == "__main__":
    test_connections()
    verify_outputs()