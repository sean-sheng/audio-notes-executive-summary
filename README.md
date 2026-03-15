# meeting-notes

Convert any meeting recording into structured executive notes in two steps:

1. **Transcribe** — [Whisper](https://github.com/openai/whisper) (local, open-source) converts your audio to `raw_script.txt`
2. **Summarize** — Claude API turns the transcript into `meeting_summary.md` using a structured executive prompt

Supports M4A, MP3, MP4, WAV, and any other format Whisper accepts.

## Output

| File | Description |
|---|---|
| `raw_script.txt` | Raw Whisper transcript |
| `meeting_summary.md` | Structured executive notes |

The summary follows this structure:
- **Executive Summary** — narrative format, readable in under 5 minutes
- **Timeline of Discussion** — chronological reconstruction with key concepts explained inline
- **Key Concepts Explained** — glossary of technical/business terms
- **Action Items** — owner, action, priority, due date
- **Strategic Signals** — market positioning, product direction, competitive insights
- **Appendix A** — recommended reading for every concept raised

## Requirements

- Python 3.8+
- `ANTHROPIC_API_KEY` environment variable ([get one here](https://console.anthropic.com/))
- `ffmpeg` (required by Whisper for audio decoding)

```bash
brew install ffmpeg       # macOS
sudo apt install ffmpeg   # Ubuntu/Debian
```

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/meeting-notes.git
cd meeting-notes
pip install -r requirements.txt
```

## Usage

### Full pipeline (transcribe + summarize)

```bash
export ANTHROPIC_API_KEY=sk-ant-...

python transcribe_and_summarize.py recording.m4a
```

Output files are written to the current working directory alongside `prompt.md`.

### Re-summarize an existing transcript

If you already have `raw_script.txt` and just want to re-run the Claude step:

```bash
python transcribe_and_summarize.py recording.m4a --skip-transcription
```

### Custom paths

```bash
python transcribe_and_summarize.py /path/to/recording.m4a \
  --prompt /path/to/prompt.md \
  --output-dir /path/to/output/
```

### All options

```
positional arguments:
  audio_file            Path to audio file (M4A, MP3, MP4, WAV, etc.)

options:
  --prompt PATH         Path to prompt.md  (default: ./prompt.md)
  --output-dir PATH     Output directory   (default: current directory)
  --skip-transcription  Skip Whisper — reuse existing raw_script.txt
```

## Customizing the prompt

`prompt.md` is the system prompt sent to Claude. Edit it to change the output structure, tone, or focus. The default prompt is tuned for senior technology executive meetings.

## Claude Code skill (optional)

If you use [Claude Code](https://claude.ai/code), you can install this as a slash command:

```bash
mkdir -p ~/.claude/skills/meeting-notes
cp SKILL.md ~/.claude/skills/meeting-notes/SKILL.md
cp transcribe_and_summarize.py ~/.claude/skills/meeting-notes/
```

Then invoke with `/meeting-notes recording.m4a` from any project directory.

## How it works

```
recording.m4a
      │
      ▼
  Whisper (base model, local)
      │
      ▼
 raw_script.txt
      │
      ▼
  Claude API (claude-opus-4-6)
  system prompt: prompt.md
      │
      ▼
 meeting_summary.md
```

Whisper runs entirely locally — no audio is sent to any external service. Only the text transcript is sent to Anthropic's API.

## Model choices

**Whisper model** — defaults to `base` (139MB, good speed/accuracy balance). Change the model in `transcribe_and_summarize.py`:

| Model | Size | Speed | Accuracy |
|---|---|---|---|
| `tiny` | 39MB | fastest | lower |
| `base` | 139MB | fast | good |
| `small` | 244MB | medium | better |
| `medium` | 769MB | slow | high |
| `large` | 1.5GB | slowest | best |

**Claude model** — defaults to `claude-opus-4-6`. Change in `transcribe_and_summarize.py` if needed.

## License

MIT
