#!/usr/bin/env python3
"""
Meeting Notes Pipeline
1. Transcribe M4A -> raw_script.txt using Whisper
2. Summarize raw_script.txt -> meeting_summary.md using Claude API + prompt.md
"""

import sys
import os
import argparse
import json
import anthropic


def load_claude_settings():
    """Load Claude settings from ~/.claude/settings.json."""
    settings_path = os.path.expanduser("~/.claude/settings.json")
    if not os.path.exists(settings_path):
        return {}

    with open(settings_path, "r", encoding="utf-8") as f:
        settings = json.load(f)

    return settings.get("env", {})


def stitch_audio_files(audio_files: list, output_dir: str) -> str:
    """Stitch multiple audio files into final_input.m4a using ffmpeg."""
    import subprocess

    stitch_file = os.path.join(output_dir, "stitch.txt")
    final_input = os.path.join(output_dir, "final_input.m4a")

    # Create stitch.txt with ffmpeg concat format
    with open(stitch_file, "w", encoding="utf-8") as f:
        for audio_file in audio_files:
            # Convert to absolute path for ffmpeg
            abs_path = os.path.abspath(audio_file)
            f.write(f"file '{abs_path}'\n")

    print(f"Created {stitch_file} with {len(audio_files)} files")
    print(f"Stitching audio files into {final_input} ...")

    # Run ffmpeg to concatenate files
    result = subprocess.run(
        ["ffmpeg", "-f", "concat", "-safe", "0", "-i", stitch_file, "-c", "copy", final_input],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        print(f"ERROR: ffmpeg failed:\n{result.stderr}")
        sys.exit(1)

    print(f"Successfully stitched {len(audio_files)} files -> {final_input}")
    return final_input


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

    # Load Claude settings from ~/.claude/settings.json
    env = load_claude_settings()
    base_url = env.get("ANTHROPIC_BASE_URL") or os.environ.get("ANTHROPIC_BASE_URL")
    auth_token = env.get("ANTHROPIC_AUTH_TOKEN") or os.environ.get("ANTHROPIC_AUTH_TOKEN") or os.environ.get("ANTHROPIC_API_KEY")

    client_kwargs = {}
    if base_url:
        client_kwargs["base_url"] = base_url
    if auth_token:
        client_kwargs["auth_token"] = auth_token

    client = anthropic.Anthropic(**client_kwargs)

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
    parser.add_argument("audio_files", nargs="+", help="Path(s) to M4A (or other audio) file(s). Multiple files will be stitched together.")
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
        # Verify all audio files exist
        for audio_file in args.audio_files:
            if not os.path.exists(audio_file):
                print(f"ERROR: Audio file not found: {audio_file}")
                sys.exit(1)

        # If multiple files, stitch them together first
        if len(args.audio_files) > 1:
            audio_to_transcribe = stitch_audio_files(args.audio_files, args.output_dir)
        else:
            audio_to_transcribe = args.audio_files[0]

        transcript = transcribe(audio_to_transcribe, args.output_dir)

    # Step 2: Summarize
    summarize(transcript, args.prompt, args.output_dir)


if __name__ == "__main__":
    main()
