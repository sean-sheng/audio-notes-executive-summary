---
name: meeting-notes
description: Transcribe single or multiple M4A (or other audio) files to raw_script.txt using Whisper, then generate meeting_summary.md using Claude API + prompt.md. Multiple files are automatically stitched together. Use when user wants to convert meeting recordings into structured notes.
user_invocable: true
---

# meeting-notes

Convert an audio recording into structured executive meeting notes.

## Pipeline

1. **Stitch** (if multiple files) — ffmpeg concatenates multiple M4A files into `final_input.m4a`
2. **Transcribe** — Whisper (open-source, local) converts the audio to `raw_script.txt` in the working directory
3. **Summarize** — Claude API reads `raw_script.txt` using `prompt.md` as the system prompt and produces `meeting_summary.md`

## Usage

When the user invokes this skill, run:

```bash
python3 ~/.claude/skills/meeting-notes/transcribe_and_summarize.py <audio_file(s)> --prompt <cwd>/prompt.md --output-dir <cwd>
```

**Resolve paths:**
- `<audio_file(s)>`: one or more audio file paths (resolve relative to cwd if not absolute)
- `<cwd>/prompt.md`: `prompt.md` in the current working directory
- `<cwd>`: the current working directory (use `os.getcwd()` or the Bash `pwd`)

### Examples

```bash
# Single file (transcribe + summarize)
python3 ~/.claude/skills/meeting-notes/transcribe_and_summarize.py test.m4a

# Multiple files (stitch → transcribe → summarize)
python3 ~/.claude/skills/meeting-notes/transcribe_and_summarize.py part1.m4a part2.m4a part3.m4a

# Multiple files with wildcard
python3 ~/.claude/skills/meeting-notes/transcribe_and_summarize.py *.m4a

# Skip Whisper — re-summarize an existing raw_script.txt
python3 ~/.claude/skills/meeting-notes/transcribe_and_summarize.py test.m4a --skip-transcription

# Explicit paths
python3 ~/.claude/skills/meeting-notes/transcribe_and_summarize.py /path/to/meeting.m4a \
  --prompt /path/to/prompt.md \
  --output-dir /path/to/output/
```

## Output files

| File | Description |
|---|---|
| `stitch.txt` | List of audio files for ffmpeg (only when multiple files provided) |
| `final_input.m4a` | Concatenated audio file (only when multiple files provided) |
| `raw_script.txt` | Raw Whisper transcript |
| `meeting_summary.md` | Structured executive meeting notes |

## Requirements

- `openai-whisper` Python package (`pip install openai-whisper`)
- `anthropic` Python package (`pip install anthropic`)
- `ffmpeg` command-line tool (required for multiple file stitching)
- `ANTHROPIC_API_KEY` environment variable set
- `prompt.md` present in the working directory (or pass `--prompt`)

## After running

Report the result to the user:
- Confirm both files were created
- Show the path to `meeting_summary.md`
- Briefly describe the quality (length, sections present) if the user asked for an assessment
