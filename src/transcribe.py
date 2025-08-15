import os
import json
import time
import sys
from utils import S3Utils, WhisperUtils
from config import (
    S3_BUCKET, ENGLISH_PREFIX, TRANSCRIPT_PREFIX, 
    AWS_PROFILE, DEFAULT_MODEL
)

class AudioTranscriber:
    def __init__(self, bucket=S3_BUCKET, audio_prefix=ENGLISH_PREFIX, 
                 transcript_prefix=TRANSCRIPT_PREFIX, model_name=DEFAULT_MODEL):
        self.bucket = bucket
        self.audio_prefix = audio_prefix
        self.transcript_prefix = transcript_prefix
        self.s3_utils = S3Utils(bucket=bucket)
        self.whisper_utils = WhisperUtils(model_name=model_name)

    def save_transcript(self, key, result):
        filename = os.path.splitext(os.path.basename(key))[0] + ".json"
        target_key = f"{self.transcript_prefix}{filename}"
        with open('temp.json', 'w') as f:
            json.dump(result, f, indent=2)
        self.s3_utils.upload_file('temp.json', target_key)
        os.remove('temp.json')

    def transcribe(self, key):
        try:
            local_audio = self.s3_utils.download_file(key)
            start = time.time()
            result = self.whisper_utils.transcribe_audio(local_audio)
            duration = time.time() - start

            output = {
                "filename": key,
                "transcription": result["text"],
            }

            print(f"\n✅ Transcribed {key} in {duration:.2f} seconds.")
            self.save_transcript(key, output)
        except Exception as e:
            print(f"\n❌ Error processing {key}: {e}")
        finally:
            if 'local_audio' in locals() and os.path.exists(local_audio):
                os.remove(local_audio)

    def transcribe_all(self):
        keys = self.s3_utils.list_s3_objects(self.audio_prefix, ".mp3")
        total = len(keys)
        skipped = 0

        for idx, key in enumerate(keys, 1):
            transcript_key = f"{self.transcript_prefix}{os.path.splitext(os.path.basename(key))[0]}.json"
            if self.s3_utils.check_exists(transcript_key):
                skipped += 1
                continue

            short_key = os.path.basename(key)[:40]
            sys.stdout.write(f"\r[{idx}/{total}] Transcribing: {short_key}".ljust(100))
            sys.stdout.flush()

            self.transcribe(key)

        print(f"\n✅ Completed {total - skipped} files. Skipped {skipped} already-transcribed files.")


if __name__ == "__main__":
    transcriber = AudioTranscriber()
    transcriber.transcribe_all()