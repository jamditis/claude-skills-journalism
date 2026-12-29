---
name: interview-transcription
description: Record, transcribe, and verify interviews. Covers WhisperX with speaker labels, tool choice for sensitive audio, timestamped transcripts, and quote checks. Use when working with interview audio or video. To pull decisions and tasks from a meeting, use meeting-transcript-actions.
---

# Interview transcription

Turn a recording into a transcript that a fact-checker can trust. The recording is the evidence. The transcript is an index to it.

## Choose the tool by risk first

| Material | Use |
|----------|-----|
| Confidential source, unpublished legal or medical detail | A local tool on an encrypted computer. No cloud service |
| Sensitive but on the record | Local tool, or a cloud service that your newsroom approved in writing |
| Public event or press conference | Any tool |

## Recording setup for transcription

For pre-interview research, question design, attribution agreements, and consent scripts, use the **interview-prep** skill. The notes here cover only the recording configuration that affects transcription quality.

```python
# Standard recording configuration for clean transcription
RECORDING_SETTINGS = {
    'format': 'wav',           # Lossless for transcription
    'sample_rate': 16000,      # Whisper resamples to 16k anyway; 16k saves disk
    'channels': 1,             # Mono is fine for speech; stereo only if mics are positionally distinct
    'backup': True,            # Always run a backup recorder
}

# File naming convention
# YYYY-MM-DD_source-lastname_topic.wav
# Example: 2026-05-08_smith_budget-hearing.wav
```

**Two-device rule.** Always record on two devices. Phone as backup minimum. If using a wireless lav mic, the recorder built into the lav unit is one device; the phone running a backup app is the second.

**Mono is preferred** unless each speaker has their own dedicated microphone routed to a distinct channel. Stereo with both speakers bleeding into both channels is worse for diarization than clean mono.

## Transcription workflows

### Local transcription with speaker labels

[WhisperX](https://github.com/m-bain/whisperX) adds word timestamps and speaker labels to Whisper. Checked with version 3.8.6, which needs Python 3.10 to 3.13.

1. Install it in its own environment: `pip install whisperx`. Install `ffmpeg` too.
2. Sign in to Hugging Face and accept the terms of [pyannote/speaker-diarization-community-1](https://huggingface.co/pyannote/speaker-diarization-community-1), the default speaker model. Older guides name the 3.1 model.
3. Put a read-only token in the `HF_TOKEN` environment variable. Do not write it in a script or a command.

```bash
whisperx interview.wav --model large-v3 --language en --diarize \
  --min_speakers 2 --max_speakers 2 \
  --compute_type int8 --output_format json --output_dir transcripts
```

Use `--compute_type float16` on an NVIDIA GPU. Leave out `--diarize` if you do not need speaker labels; then no token is necessary. The models download once, and the audio stays on your computer.

This turns the JSON into a readable transcript with speaker labels:

```python
import json
from pathlib import Path


def clock(seconds: float) -> str:
    total = int(seconds)
    return f"{total // 3600:02d}:{total % 3600 // 60:02d}:{total % 60:02d}"


def readable(json_path: str) -> str:
    segments = json.loads(Path(json_path).read_text(encoding="utf-8"))["segments"]
    return "\n\n".join(
        f"[{clock(s['start'])}] {s.get('speaker', 'UNKNOWN')}: {s['text'].strip()}"
        for s in segments
    )
```

Replace `SPEAKER_00` with a name only after you listen to each voice. For several recordings, run one at a time. Each copy of `large-v3` needs several gigabytes of memory, and two files with the same name overwrite each other's output.

### Errors to expect

- **Invented text.** Whisper can write fluent sentences that nobody said, most often in silence, noise, or music. A [2024 study](https://arxiv.org/abs/2402.08021) found this in about 1% of samples. Check every passage near a long pause.
- **Lost negatives and numbers.** "Can" and "can't," and "15" and "50," change a story. Listen again.
- **Names.** Correct them from a document, not from the sound.
- **Wrong speaker.** Labels fail when people talk over each other.

### Manual transcription template

For sensitive interviews or when AI transcription fails:

```markdown
## Transcript: [Source] - [Date]

**Recording file**: [filename]
**Duration**: [XX:XX]
**Transcribed by**: [name]
**Verified against recording**: [ ] Yes / [ ] No

---

[00:00:15] **Q**: [Your question]

[00:00:45] **A**: [Source response - verbatim, including ums, pauses noted as (...)]

[00:01:30] **Q**: [Follow-up]

[00:01:42] **A**: [Response]

---

## Notes
- [Anything not captured in audio: gestures, documents shown, etc.]

## Potential quotes
- [00:01:42] "Quote that stands out" - context: [why it matters]
```

## Quotes

Log each quote that you may publish: exact words, speaker, start and end time, the question that it answers, and the recording file. Mark a quote "checked" only after a person listens to it in the recording. No script can do that step.

### Quote accuracy checklist

Before publishing any quote:

```markdown
- [ ] Listened to original recording at timestamp
- [ ] Quote is verbatim (or clearly marked as paraphrased)
- [ ] Context preserved (not cherry-picked to change meaning)
- [ ] Speaker identified correctly
- [ ] Timestamp documented for fact-checker
- [ ] Source approved quote (if agreement made)
```

## Audio from video

```bash
ffmpeg -i interview.mp4 -vn -ac 1 -ar 16000 -c:a pcm_s16le interview.wav
```

## Legal and ethical considerations

### Consent documentation

```markdown
## Recording consent record

**Date**:
**Source name**:
**Recording type**: [ ] Audio [ ] Video
**Interview type**: [ ] On record [ ] Background [ ] Off record

### Consent obtained:
- [ ] Verbal consent recorded at start of interview
- [ ] Written consent form signed
- [ ] Email confirmation of consent

### Jurisdiction notes:
- Interview location state/country:
- One-party or two-party consent jurisdiction:
- Any specific restrictions agreed:

### Agreed terms:
- [ ] Full attribution allowed
- [ ] Organization attribution only
- [ ] Anonymous source
- [ ] Review quotes before publication
- [ ] Embargo until [date]:
```

### Recording-consent jurisdiction

For the per-state breakdown of one-party vs. all-party consent, hidden-recording rules, and federal preemption, use the **interview-prep** skill.

**Always get explicit consent on recording** regardless of jurisdiction. Note the consent verbatim at the head of every transcript file (timestamp, speaker, response). Recorded consent is your best protection in every state, and it gives the fact-checker a clean starting point.

## Tools

Checked December 29, 2026.

| Tool | Runs | Notes |
|------|------|-------|
| WhisperX | Local | Whisper with word timestamps and speaker labels |
| faster-whisper | Local | Up to 4 times faster than the original Whisper code. WhisperX uses it |
| whisper.cpp | Local | Works on older computers without a GPU. No speaker names |
| MacWhisper, Buzz | Local | Desktop apps for people who do not use a command line. New Buzz versions need Apple silicon on a Mac |
| oTranscribe | Browser | Free player for typing a transcript by hand. The audio stays in your browser |
| Otter | Cloud | Its assistant can join meetings on its own; check that setting. A federal privacy lawsuit over its recording practices was still active in 2026 |
| Descript, Trint | Cloud | Text-based editing and team features |
| Rev | Cloud | Offers human transcription. People at the company hear the audio |

**Whisper models:** `large-v3` is the most accurate Whisper model, and `large-v3-turbo` is much faster with a small loss. Newer open models score better on public tests, but some give no timestamps or speaker labels. Test any new model on 10 minutes of your own audio, with your accents and room noise, before you switch.

Before you use a cloud service, find three answers in its current terms: who can hear or read the file, whether it trains models on your data, and how you delete it.

## Related skills

- **meeting-transcript-actions**, Convert a verified transcript into attributed notes, decisions, and owned actions
- **interview-prep**, Pre-interview research, question design, consent scripts, and recording-law jurisdiction
- **source-verification**, Verify source credentials before interview
- **fact-check-workflow**, Verify quotes against the recording before publication
- **foia-requests**, Get documents to inform interview questions
- **data-journalism**, Analyze data sources mentioned in interviews
- **newsroom-style**, Convert verbatim quotes into AP-style copy for publication
