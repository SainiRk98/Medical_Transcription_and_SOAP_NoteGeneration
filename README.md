# Medical Transcription & SOAP Note Generation

A fully local, privacy-centric pipeline that transcribes a doctor's audio dictation using **OpenAI Whisper** and generates a structured **SOAP note** using **Llama 3.2 via Ollama**. No data leaves your machine. No API keys required. No cost.

---

## Project Flow

```
sample_dictation.mp3
        │
        ▼
[ Whisper (small) - Local STT ]
        │
        ▼
transcript.txt  ──────────────────────────────────────────────────────────────┐
        │                                                                      │
        ▼                                                                      │
[ Llama 3.2 via Ollama - Few-shot Prompted ]                                  │
        │                                                                      │
        ▼                                                                      │
[ Validation Check - No subjective language in Objective ]                    │
        │                                                                      │
        ▼                                                                      │
soap_note.json ◄──────────────────────────────────────────────────────────────┘
```

---

## Tech Stack

| Tool | Purpose | Why Chosen |
|------|---------|------------|
| **OpenAI Whisper (small)** | Speech-to-text transcription | Local, free, handles medical terminology accurately |
| **Llama 3.2 (3B) via Ollama** | SOAP note generation | Local LLM, privacy-centric, no data leaves machine |
| **Python 3.9+** | Core scripting language | Widely supported, rich ML ecosystem |

---

## Project Structure

```
Technical_Assignment/
├── main.py                  # Main pipeline script (transcription + SOAP generation)
├── requirements.txt         # Python dependencies
├── README.md                # Project documentation
├── sample_dictation.mp3     # Input audio file (doctor-patient dictation)
├── transcript.txt           # Output: raw verbatim transcription
└── soap_note.json           # Output: structured SOAP note in JSON format
```

---

## Prerequisites

Before running the project, make sure the following are installed:

### 1. Python 3.9+
Download from https://www.python.org/downloads/

### 2. FFmpeg (required by Whisper for audio processing)
```bash
winget install ffmpeg
```
After installation, restart your terminal.

### 3. Ollama
Download from https://ollama.com/download and install.

### 4. Pull Llama 3.2 model
```bash
ollama pull llama3.2
```
This downloads the ~2GB model once. Ollama runs automatically in the background after installation.

---

## Setup & Run

### Step 1 - Clone the repository
```bash
git clone <your-repo-url>
cd Technical_Assignment
```

### Step 2 - Install Python dependencies
```bash
pip install -r requirements.txt
```

### Step 3 - Place the audio file
Ensure `sample_dictation.mp3` is in the project root directory.

### Step 4 - Run the pipeline
```bash
python main.py
```

---

## What Happens When You Run

1. **Whisper loads** the `small` model (~461MB, downloads once on first run)
2. **Transcription** - `sample_dictation.mp3` is transcribed verbatim into text
3. `transcript.txt` is saved to disk
4. **SOAP Generation** - transcript is sent to Llama 3.2 via Ollama using a few-shot prompt
5. **Validation check** runs to ensure no subjective language leaked into Objective section
6. `soap_note.json` is saved to disk
7. Both outputs are printed to terminal

---

## Input

| File | Description |
|------|-------------|
| `sample_dictation.mp3` | Audio recording of a doctor-patient consultation |

---

## Output

### transcript.txt
Raw verbatim transcription of the audio dictation.

```
What brings you in? Hi. I've had this pain on the outside of my right elbow...
```

### soap_note.json
Structured SOAP note in JSON format.

```json
{
  "Subjective": "Sharp right elbow pain rated 4/10, onset several months ago. Pain is achy and sometimes sharp, worsened by wrist movements and lifting heavy objects. Relieved by rest. Tried ibuprofen and OTC topical ointments with partial relief. No prior similar episodes. Right-handed patient.",
  "Objective": "Tenderness on palpation of lateral epicondyle. No pain on medial palpation. No redness or swelling. No deformity. Full ROM of elbow and hand. Wrist extension and flexion with elbow in full extension reproduces pain. No pain with elbow flexion or shoulder movements. No pain with pronation/supination.",
  "Assessment": "Lateral epicondylitis (Tennis Elbow) - likely due to repetitive wrist extensor strain at work.",
  "Plan": "Activity modifications at work (avoid repetitive wrist extensor use). Compression sleeve. Continue Tylenol/NSAIDs for pain. Physical therapy to improve mobility and strength. Apply ice for pain/swelling. Imaging not required at this stage. Expected resolution in 2-6 months."
}
```

---

## SOAP Note Structure

| Section | Description |
|---------|-------------|
| **S - Subjective** | What the patient reports: symptoms, history, pain description, medications tried |
| **O - Objective** | What the doctor observed: physical exam findings, palpation, ROM tests, imaging |
| **A - Assessment** | Doctor's diagnosis or clinical impression |
| **P - Plan** | Treatment plan, medications, follow-up instructions |

---

## Bonus Feature - Validation Check

The pipeline includes a logic check that ensures no subjective patient-reported language leaks into the Objective section.

```
✅ Validation Passed: No subjective language in Objective section.
```

If subjective keywords like `"feels"`, `"reports"`, `"complains"`, `"says"` are found in the Objective section, a warning is raised:

```
⚠️  WARNING: Subjective language found in Objective section: ['says']
```

---

## Prompt Engineering Approach

Used **few-shot prompting** to guide Llama 3.2:
- Provided a complete example of input dictation → expected SOAP JSON output
- Explicitly instructed the model to capture both **positive and negative findings** (e.g. "No redness or swelling")
- Enforced flat JSON output with exactly 4 string keys to prevent nested objects

---

## Notes

- First run will download the Whisper `small` model (~461MB) to the specified `download_root`
- Ollama must be running in the background (it starts automatically after installation)
- CPU-only mode is used (no GPU required), so transcription and SOAP generation may take a few minutes
- All processing is done locally - no internet connection required after initial model downloads
