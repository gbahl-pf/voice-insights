# filepath: /Users/gauri.bahl/Desktop/voiceinsights-lang-detector/src/main.py
import subprocess

def main():
    # Run the language detection script
    subprocess.run(["python3", "lang_detect.py"])
    
    # Run the transcription script
    subprocess.run(["python3", "transcribe.py"])

if __name__ == "__main__":
    main()