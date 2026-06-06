# Contextual Alarm

**An alarm clock that generates a personalised morning message using the Claude API, plays it aloud, and only stops when it detects you have physically gotten out of bed — verified by WiFi motion sensing.**

Standard alarms have two failure modes: they are easy to dismiss without waking, and they say nothing meaningful. This project addresses both. The alarm cannot be swiped away — it stops only when the WiFi CSI sensor detects genuine movement in the room. And rather than a generic tone, it delivers a message generated at the moment of waking that acknowledges what you are actually carrying — your work, your plans, your context — and connects today to something worth getting up for.

---

## Finding

The unexpected finding was how much the **framing of the wake message** matters relative to the mechanics of the alarm itself. A tone can be ignored. A voice reading a sentence that is specifically about you and specifically about today is harder to tune out. The Claude API, given a detailed context prompt, reliably produces messages that feel written rather than generated — warm, specific, and proportionate.

The second finding: using **WiFi CSI motion detection as the snooze-prevention mechanism** is more robust than expected. The `motion` field from the ambient server (derived from inter-frame CSI amplitude variance) crosses the 0.3 threshold reliably within 10–15 seconds of someone standing up and moving, and rarely triggers on a person shifting in bed. The system waits for this signal before declaring victory and silencing the alarm.

---

## Wake Sequence

```
07:10 → Check time (5 s polling loop)
   │
   ▼
Generate message via Claude API
   │  Model: claude-sonnet-4-20250514
   │  Context: name, degree, recent projects, today's plan
   │  Constraint: 4 sentences, warm, direct, no emojis
   ▼
Print message to terminal
   │
   ▼
Start alarm audio  (afplay, looped, volume 3)  ← background thread
   │
   ▼
Speak message  (macOS `say`, Daniel voice, 160 wpm)
   │
   ▼
Poll WiFi CSI server every 0.5 s
   │  motion > 0.3  OR  std > 2.5  → you're up
   │  no server response for 15 s  → fail-safe stop
   ▼
Silence alarm + speak "Good morning. Go build something."
```

---

## The Prompt

The Claude prompt is the heart of the system. It provides:

- **Identity:** who is waking up and what they are studying
- **Recent history:** what was built in the last few days (updated manually each night)
- **Today's plan:** where they are going, what they will do
- **Tone constraints:** warm, empathetic, human, no emojis, 4 sentences, speak directly

This context-grounding is what separates the output from a motivational quote generator. The message is anchored to real, specific, recent events — which means it reads as written by someone who was paying attention.

---

## Fail-safes

| Scenario | Behaviour |
|----------|-----------|
| Claude API unreachable | Falls back to a hardcoded message |
| WiFi CSI server offline | Alarm stops after 15 s timeout (fail-open) |
| Motion never detected | Alarm stops after 15 s no-response window |
| Process killed | `afplay` subprocess dies with the parent |

---

## Quick Start

```bash
# Set your Anthropic API key in environment
export ANTHROPIC_API_KEY=sk-ant-...

# Edit WAKE_TIME and the context inside get_pep_talk() to match your situation
python3 alarm.py

# The alarm will fire at the configured time
# Place an ESP32 running RuView firmware in the room for motion-stop to work
# Without it, the alarm stops after 15 s of no CSI response (fail-safe)
```

---

## Customisation

**Change the wake time:**
```python
WAKE_TIME = "07:10"   # 24-hour HH:MM
```

**Update the context prompt** in `get_pep_talk()` — add what you did yesterday, what is planned today. The quality of the message scales directly with the specificity of the context.

**Change the voice:**
```bash
say -v ?    # list all available macOS voices
```

---

## Requirements

- macOS (uses `afplay` and `say`)
- Python 3.9+ (standard library + `urllib`)
- An Anthropic API key
- Optional: ESP32-S3 + RuView ambient server on `localhost:8773` for motion detection

---

## Stack

- **Python 3** — standard library only (`subprocess`, `urllib`, `threading`, `datetime`)
- **Claude API** (Anthropic) — personalised message generation
- **macOS `say`** — text-to-speech with Daniel neural voice
- **macOS `afplay`** — audio playback
- **RuView ambient server** (optional) — CSI motion detection for alarm stop
