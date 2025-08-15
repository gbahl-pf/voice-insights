# Voice Insights

## Overview
Voice Insights is a Python application designed to detect languages and transcribe audio files stored in an S3 bucket using the Whisper model. The application processes audio files, detects their languages, and transcribes them if they haven't been transcribed already.

## Features
- Detects the language of audio files.
- Transcribes audio files into text.
- Utilizes AWS S3 for storage and retrieval of audio files and transcripts.

## Setup Instructions

### Prerequisites
- Python 3.x
- AWS account with S3 access
- AWS credentials configured

### Installation
1. Clone the repository:
   ```
   git clone <repository-url>
   cd voice-insights
   ```

2. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

### Usage
1. Update the configuration variables in `src/lang_detect.py` and `src/transcribe.py` with your S3 bucket details.
2. Run the application:
   ```
   python src/main.py
   ```

## License
This project is licensed under the MIT License. See the LICENSE file for details.