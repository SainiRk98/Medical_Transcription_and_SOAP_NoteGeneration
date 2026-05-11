import whisper
import json
import requests

AUDIO_FILE = "sample_dictation.mp3"
OLLAMA_URL = "http://localhost:11434/api/generate"

# ── Part A: Transcription ──────────────────────────────────────────────────────
print("Loading Whisper model...")
model = whisper.load_model("small", download_root="D:\\whisper_models")

print("Transcribing audio...")
transcript = model.transcribe(AUDIO_FILE, language="en", fp16=False)["text"].strip()

with open("transcript.txt", "w") as f:
    f.write(transcript)

print("\n--- TRANSCRIPT ---")
print(transcript)

# ── Part B: SOAP Note Generation ───────────────────────────────────────────────
print("\nGenerating SOAP note...")

prompt = f"""You are a clinical documentation specialist. Convert medical dictation into a structured SOAP note.

STRICT RULES:
- Subjective: ONLY what the patient reports - symptoms, pain description, history, medications tried, lifestyle.
- Objective: ONLY what the DOCTOR observed or performed - palpation findings, range of motion tests, swelling, redness, lab results, imaging. IMPORTANT: Capture both positive AND negative findings exactly as stated (e.g. "No redness or swelling", "No pain on medial palpation").
- Assessment: Doctor's diagnosis or clinical impression.
- Plan: Treatment, medications, follow-up instructions.

EXAMPLE:
Dictation: "Patient reports sharp knee pain 7/10 for 2 days. On exam, mild swelling around patella, tenderness on medial joint line. No redness. Range of motion limited. X-ray negative for fracture. Diagnosis: medial meniscus tear. Plan: rest, ice, PT for 4 weeks, MRI if no improvement."
Output:
{{"Subjective": "Sharp right knee pain rated 7/10, onset 2 days ago. No prior similar episodes.", "Objective": "Mild peripatellar swelling. Tenderness on medial joint line. No redness. Limited ROM. X-ray negative for fracture.", "Assessment": "Suspected medial meniscus tear.", "Plan": "Rest, ice, physical therapy x4 weeks. MRI if symptoms persist."}}

Return ONLY a flat JSON object with exactly 4 string keys: Subjective, Objective, Assessment, Plan. Each value must be a plain string. No extra text, no markdown.

Medical Dictation:
{transcript}

JSON Output:"""

response = requests.post(OLLAMA_URL, json={
    "model": "llama3.2",
    "prompt": prompt,
    "stream": False
}, timeout=300)
response.raise_for_status()
raw = response.json()["response"].strip()
soap = json.loads(raw[raw.find("{"):raw.rfind("}") + 1])

# ── Bonus: Validation ──────────────────────────────────────────────────────────
subjective_keywords = ["feels", "reports", "complains", "says", "states", "rates pain", "patient says"]
obj = soap.get("Objective", "")
obj_text = json.dumps(obj).lower() if isinstance(obj, dict) else str(obj).lower()
violations = [kw for kw in subjective_keywords if kw in obj_text]
if violations:
    print(f"\n⚠️  WARNING: Subjective language in Objective section: {violations}")
else:
    print("\n✅ Validation Passed: No subjective language in Objective section.")

# ── Save Output ────────────────────────────────────────────────────────────────
with open("soap_note.json", "w") as f:
    json.dump(soap, f, indent=2)

print("\n--- SOAP NOTE ---")
for section, content in soap.items():
    print(f"\n{section}:\n{content}")

print("\n✅ Done! Files saved: transcript.txt, soap_note.json")
