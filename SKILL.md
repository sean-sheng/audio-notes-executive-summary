---
name: meeting-notes
description: Transcribe an M4A (or other audio) file to raw_script.txt using Whisper, then generate meeting_summary.md using Claude API + prompt.md in the current working directory. Use when user wants to convert a meeting recording into structured notes.
user_invocable: true
---

# meeting-notes

Convert an audio recording into structured executive meeting notes.

## Pipeline

1. **Transcribe** — Whisper (open-source, local) converts the audio to `raw_script.txt` in the working directory
2. **Summarize** — Claude API reads `raw_script.txt` using `prompt.md` as the system prompt and produces `meeting_summary.md`

## Usage

When the user invokes this skill (e.g. `/meeting-notes test.m4a`), run:

```bash
python3 ~/.claude/skills/meeting-notes/transcribe_and_summarize.py <audio_file> --prompt <cwd>/prompt.md --output-dir <cwd>
```

**Resolve paths:**
- `<audio_file>`: the path provided by the user (resolve relative to cwd if not absolute)
- `<cwd>/prompt.md`: `prompt.md` in the current working directory
- `<cwd>`: the current working directory

### Examples

```bash
# Full pipeline (transcribe + summarize)
python3 ~/.claude/skills/meeting-notes/transcribe_and_summarize.py recording.m4a

# Skip Whisper — re-summarize an existing raw_script.txt
python3 ~/.claude/skills/meeting-notes/transcribe_and_summarize.py recording.m4a --skip-transcription
```

## Output files

| File | Description |
|---|---|
| `raw_script.txt` | Raw Whisper transcript |
| `meeting_summary.md` | Structured executive meeting notes |

## Requirements

- `openai-whisper` and `anthropic` Python packages
- `ANTHROPIC_API_KEY` environment variable
- `prompt.md` in the working directory

## After running

Report to the user:
- Confirm both files were created
- Show the path to `meeting_summary.md`
- Briefly describe quality (sections present, length) if assessment was requested
