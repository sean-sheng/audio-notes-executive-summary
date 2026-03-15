#!/usr/bin/env python3
"""
Meeting Notes Pipeline
1. Transcribe M4A -> raw_script.txt using Whisper
2. Summarize raw_script.txt -> meeting_summary.md using Claude API + prompt.md
"""

import sys
import os
import argparse
import anthropic


def transcribe(audio_path: str, output_dir: str) -> str:
    """Transcribe audio file to text using Whisper, return transcript text."""
    import whisper

    print(f"Loading Whisper model (base)...")
    model = whisper.load_model("base")

    print(f"Transcribing {audio_path} ...")
    result = model.transcribe(audio_path, fp16=False)
    transcript = result["text"].strip()

    out_path = os.path.join(output_dir, "raw_script.txt")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(transcript)

    print(f"Transcript saved -> {out_path} ({len(transcript)} chars)")
    return transcript


def summarize(transcript: str, prompt_path: str, output_dir: str) -> str:
    """Send transcript + prompt to Claude, save meeting_summary.md."""
    if not os.path.exists(prompt_path):
        raise FileNotFoundError(f"Prompt file not found: {prompt_path}")

    with open(prompt_path, "r", encoding="utf-8") as f:
        system_prompt = f.read().strip()

    client = anthropic.Anthropic()

    print("Sending to Claude (claude-opus-4-6) for summarization...")
    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=8192,
        system=system_prompt,
        messages=[
            {
                "role": "user",
                "content": f"Here is the meeting transcript:\n\n{transcript}"
            }
        ],
        thinking={"type": "adaptive"},
    ) as stream:
        summary = ""
        for text in stream.text_stream:
            print(text, end="", flush=True)
            summary += text

    print()  # newline after streaming

    out_path = os.path.join(output_dir, "meeting_summary.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(summary)

    print(f"\nSummary saved -> {out_path}")
    return summary


def main():
    parser = argparse.ArgumentParser(description="Transcribe audio and generate meeting notes")
    parser.add_argument("audio_file", help="Path to the M4A (or other audio) file")
    parser.add_argument(
        "--prompt",
        default=os.path.join(os.getcwd(), "prompt.md"),
        help="Path to prompt.md (default: ./prompt.md)",
    )
    parser.add_argument(
        "--output-dir",
        default=os.getcwd(),
        help="Directory to write raw_script.txt and meeting_summary.md (default: cwd)",
    )
    parser.add_argument(
        "--skip-transcription",
        action="store_true",
        help="Skip Whisper — use existing raw_script.txt in output-dir",
    )
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)

    # Step 1: Transcribe
    if args.skip_transcription:
        raw_path = os.path.join(args.output_dir, "raw_script.txt")
        if not os.path.exists(raw_path):
            print(f"ERROR: --skip-transcription set but {raw_path} not found.")
            sys.exit(1)
        with open(raw_path, "r", encoding="utf-8") as f:
            transcript = f.read()
        print(f"Using existing transcript from {raw_path}")
    else:
        if not os.path.exists(args.audio_file):
            print(f"ERROR: Audio file not found: {args.audio_file}")
            sys.exit(1)
        transcript = transcribe(args.audio_file, args.output_dir)

    # Step 2: Summarize
    summarize(transcript, args.prompt, args.output_dir)


if __name__ == "__main__":
    main()
