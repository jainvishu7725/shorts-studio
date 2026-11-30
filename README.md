# Shorts Studio — Phase 1 (Production Foundation)

A local Streamlit dashboard and SQLite project management engine designed specifically for **semi-automated Hindi animated YouTube Shorts** with dual human approval checkpoints.

---

## 📺 Channel & Video Configuration

- **Channel Niche:** Entertainment and Storytelling (कहानियाँ, रोमांच, लोक कथाएँ)
- **Primary Language:** Hindi (हिंदी)
- **Voiceover Persona:** Female (गर्मजोशी एवं नाटकीय वाचन)
- **Visual Style:** Animated Videos (2D/3D Cartoon, Folklore, Anime)
- **Format:** YouTube Shorts (Vertical 9:16)
- **Resolution:** 1080 × 1920
- **Target Duration:** 30–45 seconds
- **Publishing Frequency:** 1 Short per day
- **Automation Level:** Semi-automated
- **Script Approval:** Manual (Mandatory Human Review)
- **Final Video Approval:** Manual (Mandatory Human Review)

---

## 🚀 12-Stage Production Pipeline

1. **Idea Generation:** Story concept, premise & folklore hooks
2. **Topic Research:** Historical, moral or dramatic angle exploration
3. **Script Generation:** Hindi narration, timestamps & scene tags
4. **Script Approval (Checkpoint 1):** Mandatory human verification & revision
5. **Storyboard Generation:** Scene-by-scene prompts & visual planning
6. **Animation Asset Creation:** Character & environment generation
7. **Female Hindi Voiceover:** High-fidelity TTS speech synthesis
8. **Subtitle Generation:** Timed dynamic Hindi captions
9. **Video Editing:** Vertical 9:16 assembly with music & SFX
10. **Quality Checking:** Aspect ratio, audio levels & sync validation
11. **Final Video Approval (Checkpoint 2):** Mandatory human playback & metadata review
12. **YouTube Publishing:** Scheduled private/unlisted automated upload

---

## 🛡️ Dual Human Approval System

1. **Script Approval Gate:**
   - Displays Title, Story Idea, Opening Hook, Complete Hindi Narration, and Estimated Duration.
   - Actions: `Approve Script`, `Edit Script`, `Regenerate Script`, `Reject Script`.
   - **Enforcement:** Code-level gating strictly prevents advancing beyond stage 4 (Script Approval) into animation/video generation unless the script is explicitly approved.

2. **Final Video Approval Gate:**
   - Displays 9:16 Vertical Video Preview Player, Resolution (1080x1920), Audio Track Status, Subtitle Status, and Hashtags.
   - Actions: `Approve Video`, `Reject Video`, `Regenerate Video`, `Edit Metadata`.
   - **Enforcement:** Code-level gating strictly prevents advancing to stage 12 (YouTube Publishing) without explicit video sign-off.

---

## 🗄️ SQLite Database Architecture

Located at `data/shorts_studio.db` with 9 relational tables:

1. `projects`: Core metadata (`project_id`, `title`, `idea`, `description`, `language`, `voice`, `visual_style`, `duration`, `status`, `is_archived`, `last_error`, `created_at`, `updated_at`).
2. `scripts`: Versioned scripts (`id`, `project_id`, `title`, `opening_hook`, `narration_hindi`, `estimated_duration`, `version`, timestamps).
3. `storyboards`: Scene breakdowns (`id`, `project_id`, `scene_number`, `scene_description`, `visual_prompt`, `duration_seconds`, `status`).
4. `assets`: Production assets (`id`, `project_id`, `asset_type`, `asset_name`, `file_path`, `status`).
5. `voiceovers`: Audio metadata (`id`, `project_id`, `voice_id`, `gender`, `language`, `audio_path`, `duration_seconds`, `status`).
6. `videos`: Rendered videos (`id`, `project_id`, `video_path`, `resolution`, `aspect_ratio`, `duration_seconds`, `audio_status`, `subtitle_status`, `status`).
7. `approvals`: Audit history of human decisions (`id`, `project_id`, `stage`, `status`, `reviewer_notes`, `reviewed_at`).
8. `publishing_history`: YouTube upload records (`id`, `project_id`, `platform`, `youtube_video_id`, `published_url`, `privacy_status`, `status`, `error_message`).
9. `activity_log`: Detailed timeline tracking (`id`, `project_id`, `event`, `details`, `created_at`).

---

## 💻 Setup & Running Locally

### Prerequisites
- Python 3.10+ (Python 3.11/3.13 supported)

### Quick Start
```powershell
# Navigate into project directory
cd "C:\Users\ADMIN\.gemini\antigravity\scratch\shorts-studio"

# Install dependencies
pip install -r requirements.txt

# Run the Streamlit Dashboard
streamlit run app.py
```

### Running Automated Tests
```powershell
pytest -v tests/test_phase1.py
```

---

## 🔒 Security & Credentials Policy

- Real API credentials must be kept in `.env` (copy from `.env.example`).
- `.env` and `*.db` files are strictly excluded via `.gitignore`.
- API keys are never stored in the database or rendered on the dashboard.
- External paid APIs and YouTube publishing are deliberately disconnected in Phase 1 until explicit authorization.
