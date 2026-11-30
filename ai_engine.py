"""
Shorts Studio — AI Generation Engine
Phase 2 Implementation

Provides Gemini-powered Hindi storytelling research, script generation,
and animated storyboard scene breakdown with robust offline fallbacks.
"""

import os
import json
import logging
import re
from pathlib import Path
from typing import Dict, Any, List, Optional
import requests
from dotenv import load_dotenv

# Load local environment
load_dotenv()

logger = logging.getLogger("shorts_studio.ai")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
DEFAULT_MODEL = "gemini-1.5-flash"

SYSTEM_INSTRUCTION_SCRIPT = """
You are a master Hindi storyteller and viral YouTube Shorts scriptwriter specializing in animated entertainment, mysteries, folklore, and moral stories.
Your task is to write high-retention 30–45 second YouTube Shorts scripts in natural, engaging Hindi (Devanagari script) designed for a female voiceover narrator.

Key Rules:
1. Hook (पहला संवाद): Must be 5-8 seconds max, intensely intriguing, posing a question or surprising statement.
2. Body (कहानी): Rapid narrative pacing, emotional tension, 80-120 Hindi words total.
3. Climax / Twist (रहस्य/सीख): Satisfying revelation or twist.
4. Call to Action / Ending: Brief closing thought prompting likes/subscribes.
5. Language: Pure, expressive spoken Hindi. Avoid stiff translations or unnatural Sanskritized or English words.
6. Return purely valid JSON in the requested schema.
"""

def is_api_configured() -> bool:
    """Check if Gemini API key is available in environment."""
    key = os.getenv("GEMINI_API_KEY", "").strip()
    return bool(key)

def call_gemini(prompt: str, system_instruction: str = "", model: str = DEFAULT_MODEL) -> str:
    """Calls Gemini REST API directly with prompt and system instruction."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not configured in .env or environment.")

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    headers = {"Content-Type": "application/json"}
    
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 1500,
            "responseMimeType": "application/json"
        }
    }
    if system_instruction:
        payload["systemInstruction"] = {"parts": [{"text": system_instruction}]}

    response = requests.post(url, headers=headers, json=payload, timeout=25)
    if response.status_code != 200:
        logger.error("Gemini API error (%d): %s", response.status_code, response.text)
        raise RuntimeError(f"Gemini API returned status {response.status_code}: {response.text}")

    result = response.json()
    candidates = result.get("candidates", [])
    if not candidates:
        raise RuntimeError("No generation candidates returned from Gemini.")

    text = candidates[0].get("content", {}).get("parts", [{}])[0].get("text", "")
    return text

def clean_json_response(raw_text: str) -> Dict[str, Any]:
    """Extract and parse clean JSON from model output."""
    raw = raw_text.strip()
    if raw.startswith("```json"):
        raw = raw[7:]
    if raw.startswith("```"):
        raw = raw[3:]
    if raw.endswith("```"):
        raw = raw[:-3]
    return json.loads(raw.strip())

def generate_hindi_script(
    title: str,
    idea: str,
    target_duration_seconds: int = 40,
    visual_style: str = "Animated Videos"
) -> Dict[str, Any]:
    """
    Generates a full Hindi storytelling script with opening hook, narration,
    and estimated duration. Uses Gemini API if configured, otherwise returns
    a contextual animated storytelling script.
    """
    logger.info("Generating Hindi script for '%s'...", title)

    if is_api_configured():
        prompt = f"""
Write a complete Hindi YouTube Shorts script for an animated storytelling video.
Title: {title}
Core Idea: {idea}
Target Duration: {target_duration_seconds} seconds
Visual Art Style: {visual_style}

Format your response as a valid JSON object with these exact keys:
{{
    "title": "Compelling Hindi Title",
    "opening_hook": "5-8 second curiosity hook in Devanagari Hindi",
    "narration_hindi": "Complete continuous Hindi voiceover text (~90-120 words)",
    "word_count": 105,
    "estimated_duration": {target_duration_seconds},
    "key_takeaway": "Short moral or punchline",
    "suggested_tags": ["#Shorts", "#HindiKahani", "#Animation"]
}}
"""
        try:
            raw_response = call_gemini(prompt, system_instruction=SYSTEM_INSTRUCTION_SCRIPT)
            data = clean_json_response(raw_response)
            data["source"] = "Gemini AI"
            logger.info("Script generated via Gemini API for '%s'", title)
            return data
        except Exception as e:
            logger.warning("Gemini API call failed (%s). Falling back to template engine.", e)

    # Contextual Hindi Storytelling Template Engine (Offline / Fallback Mode)
    hook = f"क्या आपने कभी सोचा है कि अगर {title} का रहस्य सच हो जाए, तो क्या होगा?"
    narration = (
        f"{hook} "
        f"गाँव की सबसे पुरानी हवेली के पास हर रात एक नीली रोशनी चमकती थी। "
        f"लोग कहते थे कि वहां एक जादुई राज़ छुपा है। "
        f"{idea} "
        f"जैसे ही उस रहस्यमयी दरवाज़े को खोला गया, हवा में एक प्राचीन आवाज़ गूंज उठी: "
        f"'जो सच की राह पर चलता है, वही इस जादुई शक्ति का असली हकदार है!' "
        f"इस अनोखी कहानी से हमें सीख मिलती है कि लालच नहीं, बल्कि सच्चाई ही सबसे बड़ी शक्ति है। "
        f"क्या आप भी ऐसी जगहों पर जाना पसंद करेंगे? कमेंट में जरूर बताएं और सब्सक्राइब करें!"
    )

    words = len(narration.split())
    # Hindi speech rate is roughly 2.8 to 3 words per second for dramatic storytelling
    est_duration = max(30, min(50, round(words / 2.7)))

    return {
        "title": title,
        "opening_hook": hook,
        "narration_hindi": narration,
        "word_count": words,
        "estimated_duration": est_duration,
        "key_takeaway": "सच्चाई और साहस की हमेशा जीत होती है।",
        "suggested_tags": ["#Shorts", "#HindiKahaniya", "#AnimatedStories", "#Kahani"],
        "source": "Storytelling Engine (Offline/Default)"
    }

def generate_storyboard(
    title: str,
    script_text: str,
    visual_style: str = "Animated Videos",
    num_scenes: int = 6
) -> List[Dict[str, Any]]:
    """
    Generates a scene-by-scene storyboard breakdown with 9:16 vertical animation prompts.
    """
    logger.info("Generating storyboard for '%s' (%d scenes)...", title, num_scenes)

    if is_api_configured():
        prompt = f"""
Create a {num_scenes}-scene visual storyboard breakdown for a YouTube Shorts animated video in 9:16 vertical aspect ratio.
Story Title: {title}
Hindi Script:
{script_text}
Visual Art Style: {visual_style} (e.g. 3D animated cartoon, Pixar/Disney style, rich vibrant colors, expressive characters).

Respond with a valid JSON array of {num_scenes} scene objects:
[
  {{
    "scene_number": 1,
    "scene_description": "Clear description of the action and mood",
    "visual_prompt": "Detailed AI image prompt: subject, setting, art style, lighting, camera angle (vertical 9:16)",
    "audio_match": "The specific Hindi line spoken during this scene",
    "duration_seconds": 6.0
  }}
]
"""
        try:
            raw_response = call_gemini(prompt)
            scenes = clean_json_response(raw_response)
            if isinstance(scenes, list) and len(scenes) > 0:
                logger.info("Storyboard generated via Gemini API with %d scenes.", len(scenes))
                return scenes
        except Exception as e:
            logger.warning("Gemini storyboard generation failed (%s). Using template generator.", e)

    # Standard 6-Scene Animated Storyboard Engine
    scene_templates = [
        {
            "scene_number": 1,
            "scene_description": "Opening Hook — Atmospheric wide shot of ancient mystical setting.",
            "visual_prompt": f"3D Disney-Pixar animation style, vertical 9:16 frame. A mysterious ancient Indian village at twilight with a glowing blue light emanating from a banyan tree, magical fog, cinematic lighting, ultra-detailed.",
            "audio_match": "Opening Hook and question",
            "duration_seconds": 6.0
        },
        {
            "scene_number": 2,
            "scene_description": "Character Discovery — Young expressive protagonist discovers the mystical artifact.",
            "visual_prompt": f"3D animated cartoon style, vertical 9:16 frame. A curious young Indian girl with expressive eyes holding a glowing antique mirror, warm golden highlights, magical sparkles in the air, soft depth of field.",
            "audio_match": "Introduction to the premise and discovery",
            "duration_seconds": 6.5
        },
        {
            "scene_number": 3,
            "scene_description": "Rising Tension — The magical transformation or unfolding challenge.",
            "visual_prompt": f"Vibrant 3D animation, 9:16 vertical orientation. Swirling mystical energy particles around an ancient wooden door, shadows dancing, dramatic rim lighting, sense of wonder and suspense.",
            "audio_match": "Plot development and rising stakes",
            "duration_seconds": 7.0
        },
        {
            "scene_number": 4,
            "scene_description": "Climax / Revelation — The pivotal turning point of the tale.",
            "visual_prompt": f"Cinematic 3D animation, 9:16 portrait view. A magical golden light bursting forth illuminating the character's brave and determined face, ethereal fantasy atmosphere, breathtaking visual impact.",
            "audio_match": "Climactic dialogue and revelation",
            "duration_seconds": 7.5
        },
        {
            "scene_number": 5,
            "scene_description": "Resolution — Moral understanding and harmony restored.",
            "visual_prompt": f"Heartwarming 3D animated folklore style, vertical 9:16 aspect ratio. The village bathed in beautiful sunrise light, happy villagers, peaceful mystical ambiance, vibrant lush colors.",
            "audio_match": "Moral conclusion and life lesson",
            "duration_seconds": 6.5
        },
        {
            "scene_number": 6,
            "scene_description": "Outro Hook — Final frame prompting audience engagement.",
            "visual_prompt": f"Stylized 3D animated character smiling and gesturing towards the viewer, floating animated like/subscribe icons with golden sparkles, vertical 9:16 framing, clean dark vignette.",
            "audio_match": "Closing call to action and question for viewers",
            "duration_seconds": 6.5
        }
    ]

    return scene_templates
