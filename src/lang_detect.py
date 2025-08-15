import boto3
from collections import Counter
from whisper.tokenizer import LANGUAGES
from utils import S3Utils, WhisperUtils
from config import (
    S3_BUCKET, CALLS_PREFIX, ENGLISH_PREFIX, 
    MIXED_PREFIX, DEFAULT_MODEL
)

def main():
    s3_utils = S3Utils(bucket=S3_BUCKET)
    whisper_utils = WhisperUtils(model_name=DEFAULT_MODEL)
    lang_counts = Counter()
    english_keys = []
    mixed_keys = []

    keys = s3_utils.list_s3_objects(CALLS_PREFIX, ".mp3")

    for idx, key in enumerate(keys, 1):
        print(f"Processing file {idx} of {len(keys)}...", end='\r')
        lang = whisper_utils.detect_language(s3_utils.download_file(key))
        if lang:
            lang_counts[lang] += 1
            if lang == "en":
                english_keys.append(key)
            else:
                mixed_keys.append(key)

    # Move files to appropriate locations
    for key in english_keys:
        s3_utils.move_object(key, ENGLISH_PREFIX)
    for key in mixed_keys:
        s3_utils.move_object(key, MIXED_PREFIX)

    # Print results
    print("\nLanguage Breakdown:")
    for lang, count in lang_counts.items():
        print(f"{LANGUAGES.get(lang, lang)}: {count} files")
    print(f"\nTotal English files: {len(english_keys)}")
    print(f"Total Mixed files: {len(mixed_keys)}")

if __name__ == "__main__":
    main()