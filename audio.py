
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")

client = OpenAI()


def transcribe_audio(audio_path: str) -> str:
    """Convert a recorded audio file into text."""

    path = Path(audio_path)

    if not path.exists():
        return f"Audio file not found: {audio_path}"

    supported_formats = {
        ".flac", ".mp3", ".mp4", ".mpeg",
        ".mpga", ".m4a", ".ogg", ".wav", ".webm"
    }

    if path.suffix.lower() not in supported_formats:
        return "Unsupported audio format."

    if path.stat().st_size > 25 * 1024 * 1024:
        return "Audio file exceeds the 25 MB limit."

    with path.open("rb") as audio_file:
        transcription = client.audio.transcriptions.create(
            model="gpt-transcribe",
            file=audio_file,
        )

    return transcription.text


if __name__ == "__main__":
    audio_path = input("Enter audio file path: ")

    result = transcribe_audio(audio_path)

    print("\nTRANSCRIPTION:\n")
    print(result)
