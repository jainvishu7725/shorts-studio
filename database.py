"""
Shorts Studio — SQLite Database Architecture & Workflow Persistence
Phase 1 Foundation

Provides schema initialization, migrations, CRUD operations, stage gating,
dual human approvals, and workflow activity logging.
"""

import sqlite3
import logging
from pathlib import Path
from datetime import datetime
import uuid
from typing import List, Dict, Optional, Tuple, Any

# Paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
LOG_DIR = BASE_DIR / "logs"
DATA_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DATA_DIR / "shorts_studio.db"
LOG_FILE = LOG_DIR / "shorts_studio.log"

# Logger Configuration
logger = logging.getLogger("shorts_studio")
logger.setLevel(logging.INFO)
if not logger.handlers:
    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setFormatter(logging.Formatter("[%(asctime)s] %(levelname)s - %(name)s: %(message)s"))
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

PIPELINE_STAGES = [
    "Idea Generation",
    "Topic Research",
    "Script Generation",
    "Script Approval",
    "Storyboard Generation",
    "Animation Asset Creation",
    "Female Hindi Voiceover",
    "Subtitle Generation",
    "Video Editing",
    "Quality Checking",
    "Final Video Approval",
    "YouTube Publishing",
]

def connect() -> sqlite3.Connection:
    """Create a thread-safe connection with row factory enabled."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    """Initializes and auto-migrates all 9 database tables."""
    try:
        with connect() as conn:
            # 1. Projects Table
            conn.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                project_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                idea TEXT NOT NULL,
                description TEXT DEFAULT '',
                language TEXT NOT NULL DEFAULT 'Hindi',
                voice TEXT NOT NULL DEFAULT 'Female',
                visual_style TEXT NOT NULL DEFAULT 'Animated Videos',
                duration TEXT NOT NULL DEFAULT '30–45 seconds',
                status TEXT NOT NULL DEFAULT 'Idea Generation',
                is_archived INTEGER NOT NULL DEFAULT 0,
                last_error TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """)

            # Migration for legacy columns if existing DB
            cursor = conn.execute("PRAGMA table_info(projects)")
            cols = [row["name"] for row in cursor.fetchall()]
            if "description" not in cols:
                conn.execute("ALTER TABLE projects ADD COLUMN description TEXT DEFAULT ''")
            if "is_archived" not in cols:
                conn.execute("ALTER TABLE projects ADD COLUMN is_archived INTEGER NOT NULL DEFAULT 0")
            if "last_error" not in cols:
                conn.execute("ALTER TABLE projects ADD COLUMN last_error TEXT")

            # 2. Scripts Table
            conn.execute("""
            CREATE TABLE IF NOT EXISTS scripts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT NOT NULL,
                title TEXT,
                opening_hook TEXT,
                narration_hindi TEXT NOT NULL,
                estimated_duration INTEGER DEFAULT 40,
                version INTEGER DEFAULT 1,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE
            )
            """)

            # 3. Storyboards Table
            conn.execute("""
            CREATE TABLE IF NOT EXISTS storyboards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT NOT NULL,
                scene_number INTEGER NOT NULL,
                scene_description TEXT,
                visual_prompt TEXT,
                duration_seconds REAL DEFAULT 4.0,
                status TEXT DEFAULT 'Pending',
                created_at TEXT NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE
            )
            """)

            # 4. Assets Table
            conn.execute("""
            CREATE TABLE IF NOT EXISTS assets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT NOT NULL,
                asset_type TEXT NOT NULL,
                asset_name TEXT NOT NULL,
                file_path TEXT,
                status TEXT DEFAULT 'Pending',
                created_at TEXT NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE
            )
            """)

            # 5. Voiceovers Table
            conn.execute("""
            CREATE TABLE IF NOT EXISTS voiceovers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT NOT NULL,
                voice_id TEXT DEFAULT 'Hindi-Female-1',
                gender TEXT DEFAULT 'Female',
                language TEXT DEFAULT 'Hindi',
                audio_path TEXT,
                duration_seconds REAL DEFAULT 0.0,
                status TEXT DEFAULT 'Pending',
                created_at TEXT NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE
            )
            """)

            # 6. Videos Table
            conn.execute("""
            CREATE TABLE IF NOT EXISTS videos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT NOT NULL,
                video_path TEXT,
                resolution TEXT DEFAULT '1080x1920',
                aspect_ratio TEXT DEFAULT '9:16',
                duration_seconds REAL DEFAULT 0.0,
                audio_status TEXT DEFAULT 'Pending',
                subtitle_status TEXT DEFAULT 'Pending',
                status TEXT DEFAULT 'Draft',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE
            )
            """)

            # 7. Approvals Table
            conn.execute("""
            CREATE TABLE IF NOT EXISTS approvals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT NOT NULL,
                stage TEXT NOT NULL,
                status TEXT NOT NULL,
                reviewer_notes TEXT,
                reviewed_at TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE
            )
            """)

            # 8. Publishing History Table
            conn.execute("""
            CREATE TABLE IF NOT EXISTS publishing_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT NOT NULL,
                platform TEXT DEFAULT 'YouTube Shorts',
                youtube_video_id TEXT,
                published_url TEXT,
                privacy_status TEXT DEFAULT 'private',
                status TEXT NOT NULL,
                error_message TEXT,
                published_at TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE
            )
            """)

            # 9. Activity Log Table
            conn.execute("""
            CREATE TABLE IF NOT EXISTS activity_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id TEXT,
                event TEXT NOT NULL,
                details TEXT,
                created_at TEXT NOT NULL
            )
            """)

            # Create Indexes for Query Speed
            conn.execute("CREATE INDEX IF NOT EXISTS idx_projects_status ON projects(status);")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_activity_proj ON activity_log(project_id);")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_approvals_proj ON approvals(project_id);")

        logger.info("Database initialized successfully at %s", DB_PATH)
    except Exception as e:
        logger.error("Failed to initialize database: %s", e)
        raise

def generate_unique_project_id() -> str:
    """Generate a collision-resistant unique project ID prefixed with SH-."""
    while True:
        pid = f"SH-{uuid.uuid4().hex[:8].upper()}"
        with connect() as conn:
            exists = conn.execute("SELECT 1 FROM projects WHERE project_id = ?", (pid,)).fetchone()
            if not exists:
                return pid

def log_activity(project_id: Optional[str], event: str, details: str = ""):
    """Record an event into the activity log."""
    now = datetime.now().isoformat(timespec="seconds")
    try:
        with connect() as conn:
            conn.execute(
                "INSERT INTO activity_log (project_id, event, details, created_at) VALUES (?, ?, ?, ?)",
                (project_id, event, details, now)
            )
        logger.info("[Activity] Proj=%s | Event=%s | Details=%s", project_id, event, details)
    except Exception as e:
        logger.error("Error logging activity: %s", e)

# ----------------- Project CRUD Operations -----------------

def create_project(
    title: str,
    idea: str,
    description: str = "",
    language: str = "Hindi",
    voice: str = "Female",
    visual_style: str = "Animated Videos",
    duration: str = "30–45 seconds"
) -> str:
    """Create a new Shorts project with validation and default Hindi entertainment settings."""
    title = (title or "").strip()
    idea = (idea or "").strip()
    description = (description or "").strip()

    if not title:
        raise ValueError("Project title cannot be empty.")
    if not idea:
        raise ValueError("Story idea cannot be empty.")

    pid = generate_unique_project_id()
    now = datetime.now().isoformat(timespec="seconds")

    try:
        with connect() as conn:
            conn.execute("""
            INSERT INTO projects (
                project_id, title, idea, description, language, voice, visual_style, duration, status, is_archived, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?)
            """, (pid, title, idea, description, language, voice, visual_style, duration, "Idea Generation", now, now))

            # Initialize Default Approval records
            conn.execute("""
            INSERT INTO approvals (project_id, stage, status, created_at)
            VALUES (?, 'Script Approval', 'Pending', ?)
            """, (pid, now))
            conn.execute("""
            INSERT INTO approvals (project_id, stage, status, created_at)
            VALUES (?, 'Final Video Approval', 'Pending', ?)
            """, (pid, now))

        log_activity(pid, "Project Created", f"Title: {title} | Language: {language}")
        return pid
    except Exception as e:
        logger.error("Database error creating project '%s': %s", title, e)
        raise

def list_projects(include_archived: bool = False) -> List[Dict[str, Any]]:
    """Return all projects ordered by newest first."""
    try:
        with connect() as conn:
            if include_archived:
                rows = conn.execute("SELECT * FROM projects ORDER BY created_at DESC").fetchall()
            else:
                rows = conn.execute("SELECT * FROM projects WHERE is_archived = 0 ORDER BY created_at DESC").fetchall()
            return [dict(r) for r in rows]
    except Exception as e:
        logger.error("Database error listing projects: %s", e)
        return []

def get_project(project_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve full project details by ID."""
    if not project_id:
        return None
    try:
        with connect() as conn:
            row = conn.execute("SELECT * FROM projects WHERE project_id = ?", (project_id,)).fetchone()
            return dict(row) if row else None
    except Exception as e:
        logger.error("Database error getting project '%s': %s", project_id, e)
        return None

def update_project(
    project_id: str,
    title: Optional[str] = None,
    idea: Optional[str] = None,
    description: Optional[str] = None,
    language: Optional[str] = None,
    voice: Optional[str] = None,
    visual_style: Optional[str] = None,
    duration: Optional[str] = None
):
    """Update editable project metadata."""
    now = datetime.now().isoformat(timespec="seconds")
    fields = []
    params = []

    if title is not None:
        title = title.strip()
        if not title:
            raise ValueError("Title cannot be blank.")
        fields.append("title = ?")
        params.append(title)
    if idea is not None:
        idea = idea.strip()
        if not idea:
            raise ValueError("Story idea cannot be blank.")
        fields.append("idea = ?")
        params.append(idea)
    if description is not None:
        fields.append("description = ?")
        params.append(description.strip())
    if language is not None:
        fields.append("language = ?")
        params.append(language)
    if voice is not None:
        fields.append("voice = ?")
        params.append(voice)
    if visual_style is not None:
        fields.append("visual_style = ?")
        params.append(visual_style)
    if duration is not None:
        fields.append("duration = ?")
        params.append(duration)

    if not fields:
        return

    fields.append("updated_at = ?")
    params.append(now)
    params.append(project_id)

    try:
        with connect() as conn:
            conn.execute(f"UPDATE projects SET {', '.join(fields)} WHERE project_id = ?", params)
        log_activity(project_id, "Project Updated", f"Modified: {', '.join([f.split(' =')[0] for f in fields[:-1]])}")
    except Exception as e:
        logger.error("Database error updating project '%s': %s", project_id, e)
        raise

def update_project_status(project_id: str, new_status: str, error_message: Optional[str] = None):
    """Safely transitions project status, records errors or clears them."""
    now = datetime.now().isoformat(timespec="seconds")
    try:
        with connect() as conn:
            conn.execute("""
            UPDATE projects
            SET status = ?, last_error = ?, updated_at = ?
            WHERE project_id = ?
            """, (new_status, error_message, now, project_id))
        
        event_desc = f"Status changed to {new_status}"
        if error_message:
            event_desc += f" (Error: {error_message})"
        log_activity(project_id, event_desc, f"Status: {new_status}")
    except Exception as e:
        logger.error("Database error updating status for '%s': %s", project_id, e)
        raise

def archive_project(project_id: str):
    """Archive a project without deleting its assets or history."""
    now = datetime.now().isoformat(timespec="seconds")
    try:
        with connect() as conn:
            conn.execute("UPDATE projects SET is_archived = 1, updated_at = ? WHERE project_id = ?", (now, project_id))
        log_activity(project_id, "Project Archived")
    except Exception as e:
        logger.error("Database error archiving project '%s': %s", project_id, e)
        raise

def unarchive_project(project_id: str):
    """Restore an archived project back to active."""
    now = datetime.now().isoformat(timespec="seconds")
    try:
        with connect() as conn:
            conn.execute("UPDATE projects SET is_archived = 0, updated_at = ? WHERE project_id = ?", (now, project_id))
        log_activity(project_id, "Project Unarchived")
    except Exception as e:
        logger.error("Database error unarchiving project '%s': %s", project_id, e)
        raise

def delete_project(project_id: str):
    """Cascade delete project and associated records."""
    try:
        with connect() as conn:
            conn.execute("DELETE FROM projects WHERE project_id = ?", (project_id,))
            conn.execute("DELETE FROM activity_log WHERE project_id = ?", (project_id,))
        logger.info("Project '%s' deleted successfully.", project_id)
    except Exception as e:
        logger.error("Database error deleting project '%s': %s", project_id, e)
        raise

# ----------------- Script & Storyboard Operations -----------------

def save_script(
    project_id: str,
    title: str,
    opening_hook: str,
    narration_hindi: str,
    estimated_duration: int = 40
) -> int:
    """Save or update script for a project."""
    now = datetime.now().isoformat(timespec="seconds")
    try:
        with connect() as conn:
            existing = conn.execute("SELECT id, version FROM scripts WHERE project_id = ? ORDER BY id DESC LIMIT 1", (project_id,)).fetchone()
            if existing:
                new_version = existing["version"] + 1
                cursor = conn.execute("""
                INSERT INTO scripts (project_id, title, opening_hook, narration_hindi, estimated_duration, version, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (project_id, title, opening_hook, narration_hindi, estimated_duration, new_version, now, now))
                sid = cursor.lastrowid
            else:
                cursor = conn.execute("""
                INSERT INTO scripts (project_id, title, opening_hook, narration_hindi, estimated_duration, version, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, 1, ?, ?)
                """, (project_id, title, opening_hook, narration_hindi, estimated_duration, now, now))
                sid = cursor.lastrowid

            # Reset approval to Pending when script changes
            conn.execute("""
            UPDATE approvals SET status = 'Pending', reviewed_at = NULL, reviewer_notes = 'Script regenerated or updated'
            WHERE project_id = ? AND stage = 'Script Approval'
            """, (project_id,))

        log_activity(project_id, "Script Saved", f"Title: {title} | Length: {len(narration_hindi)} chars")
        return sid
    except Exception as e:
        logger.error("Database error saving script for project '%s': %s", project_id, e)
        raise

def get_script(project_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve the latest script for a project."""
    try:
        with connect() as conn:
            row = conn.execute("SELECT * FROM scripts WHERE project_id = ? ORDER BY version DESC LIMIT 1", (project_id,)).fetchone()
            return dict(row) if row else None
    except Exception as e:
        logger.error("Database error getting script for project '%s': %s", project_id, e)
        return None

def save_storyboard_scenes(project_id: str, scenes: List[Dict[str, Any]]):
    """Save storyboard scenes for visual animation asset preparation."""
    now = datetime.now().isoformat(timespec="seconds")
    try:
        with connect() as conn:
            conn.execute("DELETE FROM storyboards WHERE project_id = ?", (project_id,))
            for i, scene in enumerate(scenes, 1):
                conn.execute("""
                INSERT INTO storyboards (project_id, scene_number, scene_description, visual_prompt, duration_seconds, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    project_id,
                    scene.get("scene_number", i),
                    scene.get("scene_description", ""),
                    scene.get("visual_prompt", ""),
                    scene.get("duration_seconds", 4.0),
                    scene.get("status", "Pending"),
                    now
                ))
        log_activity(project_id, "Storyboard Saved", f"{len(scenes)} scenes defined")
    except Exception as e:
        logger.error("Database error saving storyboard for '%s': %s", project_id, e)
        raise

def get_storyboard(project_id: str) -> List[Dict[str, Any]]:
    """Retrieve storyboard scenes for a project."""
    try:
        with connect() as conn:
            rows = conn.execute("SELECT * FROM storyboards WHERE project_id = ? ORDER BY scene_number ASC", (project_id,)).fetchall()
            return [dict(r) for r in rows]
    except Exception as e:
        logger.error("Database error getting storyboard for '%s': %s", project_id, e)
        return []

def trigger_ai_script_generation(project_id: str) -> Dict[str, Any]:
    """Generates Hindi script using ai_engine and stores it in database."""
    import ai_engine
    project = get_project(project_id)
    if not project:
        raise ValueError(f"Project '{project_id}' not found.")

    script_data = ai_engine.generate_hindi_script(
        title=project["title"],
        idea=project["idea"],
        target_duration_seconds=40,
        visual_style=project.get("visual_style", "Animated Videos")
    )

    save_script(
        project_id=project_id,
        title=script_data.get("title", project["title"]),
        opening_hook=script_data.get("opening_hook", ""),
        narration_hindi=script_data.get("narration_hindi", ""),
        estimated_duration=script_data.get("estimated_duration", 40)
    )

    update_project_status(project_id, "Script Approval")
    log_activity(project_id, "AI Script Generated", f"Words: {script_data.get('word_count', 0)} | Source: {script_data.get('source')}")
    return script_data

def trigger_ai_storyboard_generation(project_id: str) -> List[Dict[str, Any]]:
    """Generates storyboard scenes using ai_engine if script is approved."""
    import ai_engine
    project = get_project(project_id)
    if not project:
        raise ValueError(f"Project '{project_id}' not found.")

    approvals = get_approvals(project_id)
    script_approval = approvals.get("Script Approval", {}).get("status", "Pending")
    if script_approval != "Approved":
        raise PermissionError("Cannot generate storyboard: Script has not been approved by user.")

    script = get_script(project_id)
    if not script:
        raise ValueError(f"No script found for project '{project_id}'.")

    scenes = ai_engine.generate_storyboard(
        title=project["title"],
        script_text=script.get("narration_hindi", ""),
        visual_style=project.get("visual_style", "Animated Videos")
    )

    save_storyboard_scenes(project_id, scenes)
    update_project_status(project_id, "Storyboard Generation")
    log_activity(project_id, "AI Storyboard Generated", f"{len(scenes)} scenes generated")
    return scenes

# ----------------- Video & Asset Operations -----------------

def save_video_metadata(
    project_id: str,
    video_path: str = "",
    resolution: str = "1080x1920",
    aspect_ratio: str = "9:16",
    duration_seconds: float = 42.0,
    audio_status: str = "Ready",
    subtitle_status: str = "Ready",
    status: str = "Draft"
):
    """Save or update video generation metadata."""
    now = datetime.now().isoformat(timespec="seconds")
    try:
        with connect() as conn:
            existing = conn.execute("SELECT id FROM videos WHERE project_id = ?", (project_id,)).fetchone()
            if existing:
                conn.execute("""
                UPDATE videos
                SET video_path = ?, resolution = ?, aspect_ratio = ?, duration_seconds = ?,
                    audio_status = ?, subtitle_status = ?, status = ?, updated_at = ?
                WHERE project_id = ?
                """, (video_path, resolution, aspect_ratio, duration_seconds, audio_status, subtitle_status, status, now, project_id))
            else:
                conn.execute("""
                INSERT INTO videos (
                    project_id, video_path, resolution, aspect_ratio, duration_seconds, audio_status, subtitle_status, status, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (project_id, video_path, resolution, aspect_ratio, duration_seconds, audio_status, subtitle_status, status, now, now))
        log_activity(project_id, "Video Metadata Updated", f"Res: {resolution} | Duration: {duration_seconds}s")
    except Exception as e:
        logger.error("Database error saving video metadata for '%s': %s", project_id, e)
        raise

def get_video_metadata(project_id: str) -> Optional[Dict[str, Any]]:
    """Retrieve generated video details for a project."""
    try:
        with connect() as conn:
            row = conn.execute("SELECT * FROM videos WHERE project_id = ? ORDER BY id DESC LIMIT 1", (project_id,)).fetchone()
            return dict(row) if row else None
    except Exception as e:
        logger.error("Database error getting video metadata for '%s': %s", project_id, e)
        return None

# ----------------- Human Approval System -----------------

def set_approval(
    project_id: str,
    stage: str,
    status: str,
    reviewer_notes: str = ""
):
    """
    Sets approval status ('Approved', 'Rejected', 'Needs Revision', 'Pending')
    for either 'Script Approval' or 'Final Video Approval'.
    """
    valid_stages = ["Script Approval", "Final Video Approval"]
    valid_statuses = ["Pending", "Approved", "Rejected", "Needs Revision"]

    if stage not in valid_stages:
        raise ValueError(f"Invalid approval stage: {stage}")
    if status not in valid_statuses:
        raise ValueError(f"Invalid approval status: {status}")

    now = datetime.now().isoformat(timespec="seconds")
    try:
        with connect() as conn:
            existing = conn.execute("SELECT id FROM approvals WHERE project_id = ? AND stage = ?", (project_id, stage)).fetchone()
            if existing:
                conn.execute("""
                UPDATE approvals
                SET status = ?, reviewer_notes = ?, reviewed_at = ?
                WHERE project_id = ? AND stage = ?
                """, (status, reviewer_notes, now, project_id, stage))
            else:
                conn.execute("""
                INSERT INTO approvals (project_id, stage, status, reviewer_notes, reviewed_at, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """, (project_id, stage, status, reviewer_notes, now, now))

        log_activity(project_id, f"{stage} {status}", f"Notes: {reviewer_notes}")
        logger.info("[Approval] Project '%s' stage '%s' marked '%s'", project_id, stage, status)
    except Exception as e:
        logger.error("Database error recording approval for '%s': %s", project_id, e)
        raise

def get_approvals(project_id: str) -> Dict[str, Dict[str, Any]]:
    """Return dict of approvals keyed by stage name."""
    try:
        with connect() as conn:
            rows = conn.execute("SELECT * FROM approvals WHERE project_id = ?", (project_id,)).fetchall()
            return {r["stage"]: dict(r) for r in rows}
    except Exception as e:
        logger.error("Database error getting approvals for '%s': %s", project_id, e)
        return {}

# ----------------- Pipeline Advancement & Stage Gating -----------------

def can_advance_to_stage(project_id: str, target_stage: str) -> Tuple[bool, str]:
    """
    Enforces business rules and mandatory human approvals:
    1. Cannot proceed past 'Script Approval' (stages 5–12) unless Script is Approved.
    2. Cannot proceed to 'YouTube Publishing' (stage 12) unless Final Video is Approved.
    """
    if target_stage not in PIPELINE_STAGES:
        return False, f"Unknown pipeline stage: {target_stage}"

    target_idx = PIPELINE_STAGES.index(target_stage)
    approvals = get_approvals(project_id)

    # Rule 1: Script Approval Gate (Target stage 4 is index 4: Storyboard Generation)
    script_approval = approvals.get("Script Approval", {}).get("status", "Pending")
    if target_idx > 3 and script_approval != "Approved":
        return False, "Cannot advance beyond Script Approval until the script has been explicitly Approved by the user."

    # Rule 2: Final Video Approval Gate (Target stage 11 is index 11: YouTube Publishing)
    video_approval = approvals.get("Final Video Approval", {}).get("status", "Pending")
    if target_idx >= 11 and video_approval != "Approved":
        return False, "Cannot publish to YouTube until the final video has been explicitly Approved by the user."

    return True, "Eligible to advance."

def advance_pipeline_stage(project_id: str) -> Tuple[bool, str]:
    """Moves project to the next sequential pipeline stage if permitted."""
    project = get_project(project_id)
    if not project:
        return False, "Project not found."

    current_status = project["status"]
    if current_status not in PIPELINE_STAGES:
        # Default start
        target_stage = PIPELINE_STAGES[0]
    else:
        current_idx = PIPELINE_STAGES.index(current_status)
        if current_idx >= len(PIPELINE_STAGES) - 1:
            return False, "Project has already reached the final stage (YouTube Publishing)."
        target_stage = PIPELINE_STAGES[current_idx + 1]

    allowed, reason = can_advance_to_stage(project_id, target_stage)
    if not allowed:
        return False, reason

    update_project_status(project_id, target_stage)
    return True, f"Project advanced to '{target_stage}'."

def resume_project(project_id: str) -> Dict[str, Any]:
    """
    Inspects project records to resume from the last completed stage
    rather than restarting the entire workflow.
    """
    project = get_project(project_id)
    if not project:
        return {"status": "Error", "message": "Project does not exist."}

    approvals = get_approvals(project_id)
    script = get_script(project_id)
    video = get_video_metadata(project_id)
    current_status = project["status"]

    script_status = approvals.get("Script Approval", {}).get("status", "Pending")
    video_status = approvals.get("Final Video Approval", {}).get("status", "Pending")

    # Determine recommended recovery / next step
    if not script:
        recommended_stage = "Script Generation"
        action = "Generate or enter initial Hindi storytelling script."
    elif script_status != "Approved":
        recommended_stage = "Script Approval"
        action = f"Awaiting manual human script approval (Current status: {script_status})."
    elif not video or video.get("status") == "Draft":
        if current_status in ["Storyboard Generation", "Animation Asset Creation", "Female Hindi Voiceover", "Subtitle Generation", "Video Editing"]:
            recommended_stage = current_status
            action = f"Continue production at stage '{current_status}'."
        else:
            recommended_stage = "Storyboard Generation"
            action = "Script is approved. Ready for visual storyboard generation."
    elif video_status != "Approved":
        recommended_stage = "Final Video Approval"
        action = f"Video generated. Awaiting manual human video approval (Current status: {video_status})."
    else:
        recommended_stage = "YouTube Publishing"
        action = "Video is fully approved and ready for scheduled YouTube Shorts publishing."

    return {
        "project_id": project_id,
        "title": project["title"],
        "current_status": current_status,
        "recommended_stage": recommended_stage,
        "action_required": action,
        "script_approved": script_status == "Approved",
        "video_approved": video_status == "Approved",
        "last_error": project.get("last_error")
    }

# ----------------- Activity Log & Metrics -----------------

def get_activity_log(project_id: Optional[str] = None, limit: int = 50) -> List[Dict[str, Any]]:
    """Retrieve activity log entries."""
    try:
        with connect() as conn:
            if project_id:
                rows = conn.execute(
                    "SELECT * FROM activity_log WHERE project_id = ? ORDER BY id DESC LIMIT ?",
                    (project_id, limit)
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM activity_log ORDER BY id DESC LIMIT ?",
                    (limit,)
                ).fetchall()
            return [dict(r) for r in rows]
    except Exception as e:
        logger.error("Database error getting activity log: %s", e)
        return []

def get_dashboard_metrics() -> Dict[str, int]:
    """Calculate the 5 primary dashboard metrics required."""
    try:
        with connect() as conn:
            total = conn.execute("SELECT COUNT(*) FROM projects WHERE is_archived = 0").fetchone()[0]
            published = conn.execute("SELECT COUNT(*) FROM projects WHERE status = 'YouTube Publishing' AND is_archived = 0").fetchone()[0]
            failed = conn.execute("SELECT COUNT(*) FROM projects WHERE last_error IS NOT NULL AND last_error != '' AND is_archived = 0").fetchone()[0]
            pending_approvals = conn.execute("""
                SELECT COUNT(DISTINCT project_id) FROM approvals
                WHERE status IN ('Pending', 'Needs Revision')
            """).fetchone()[0]
            in_progress = conn.execute("""
                SELECT COUNT(*) FROM projects
                WHERE status != 'YouTube Publishing' AND is_archived = 0
            """).fetchone()[0]

            return {
                "total": total,
                "in_progress": in_progress,
                "pending_approvals": pending_approvals,
                "published": published,
                "failed": failed
            }
    except Exception as e:
        logger.error("Database error computing dashboard metrics: %s", e)
        return {"total": 0, "in_progress": 0, "pending_approvals": 0, "published": 0, "failed": 0}
