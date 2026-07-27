"""
content_library.py
Metadata templates for each sound type, plus rotation logic so the bot
doesn't post the same sound back-to-back and cycles video lengths sensibly.
Edit the TEMPLATES dict freely -- this is the easiest place to change your
channel's voice/branding without touching the generation code.
"""

import random

CHANNEL_TAGLINE = "Relaxing ambient sounds for sleep, study, and focus."

TEMPLATES = {
    "rain": {
        "display_name": "Gentle Rain",
        "titles": [
            "Gentle Rain Sounds for Deep Sleep | {hours} Hours Black Screen",
            "Soft Rain Ambience for Studying & Relaxation | {hours} Hours",
            "Peaceful Rain Sounds to Fall Asleep Fast | {hours} Hour Loop",
        ],
        "tags": ["rain sounds", "rain for sleeping", "relaxing rain",
                  "sleep sounds", "study ambience", "white noise rain", "asmr rain"],
    },
    "heavy_rain": {
        "display_name": "Heavy Rain",
        "titles": [
            "Heavy Rain Sounds for Sleeping | {hours} Hours of Deep Rainfall",
            "Intense Rain Ambience | Block Out Noise & Relax | {hours} Hours",
        ],
        "tags": ["heavy rain sounds", "rainstorm", "sleep sounds",
                  "rain white noise", "relaxing rain", "downpour sounds"],
    },
    "rain_thunder": {
        "display_name": "Rain & Thunder",
        "titles": [
            "Thunderstorm Sounds for Sleeping | Rain & Thunder | {hours} Hours",
            "Cozy Thunderstorm Ambience | Rain + Distant Thunder | {hours} Hours",
        ],
        "tags": ["thunderstorm sounds", "rain and thunder", "sleep sounds",
                  "storm ambience", "relaxing thunder", "rain sounds for sleeping"],
    },
    "ocean_waves": {
        "display_name": "Ocean Waves",
        "titles": [
            "Ocean Wave Sounds for Sleep & Relaxation | {hours} Hours",
            "Calming Beach Waves Ambience | Deep Relaxation | {hours} Hours",
        ],
        "tags": ["ocean sounds", "wave sounds", "beach ambience",
                  "sleep sounds", "relaxing ocean", "sea sounds"],
    },
    "fireplace": {
        "display_name": "Crackling Fireplace",
        "titles": [
            "Crackling Fireplace Sounds | Cozy Ambience for Sleep | {hours} Hours",
            "Relaxing Fireplace with Crackling Fire | {hours} Hour Loop",
        ],
        "tags": ["fireplace sounds", "crackling fire", "cozy ambience",
                  "sleep sounds", "fire sounds", "relaxing fireplace"],
    },
    "wind": {
        "display_name": "Soft Wind",
        "titles": [
            "Soft Wind Ambience for Sleep & Focus | {hours} Hours",
            "Gentle Wind Sounds | Calm Background Noise | {hours} Hours",
        ],
        "tags": ["wind sounds", "wind ambience", "sleep sounds",
                  "relaxing wind", "nature sounds", "study ambience"],
    },
    "brown_noise": {
        "display_name": "Brown Noise",
        "titles": [
            "Deep Brown Noise for Sleep & Focus | {hours} Hours Black Screen",
            "Brown Noise Ambience | Block Distractions & Relax | {hours} Hours",
        ],
        "tags": ["brown noise", "sleep sounds", "focus noise",
                  "deep noise", "study noise", "white noise alternative"],
    },
}

DESCRIPTION_TEMPLATE = """{title_line}

{tagline}

This {hours}-hour {display_name_lower} soundscape is generated to loop smoothly \
and play uninterrupted, perfect for sleeping, studying, meditating, or simply \
unwinding in the background.

00:00 Start

Subscribe for a new ambient soundscape uploaded daily.

#relaxingsounds #{tag_hash} #sleep #ambience
"""

# Video lengths to rotate through (in hours) -- keeps the channel from looking
# like it only ever posts one length, and gives you a spread of "short" vs
# "sleep-through-the-night" content.
DURATION_HOURS_OPTIONS = [1, 3, 8]

_last_type = None


def pick_sound_type():
    """Avoid repeating the same sound as the immediately previous post."""
    global _last_type
    choices = [k for k in TEMPLATES if k != _last_type]
    choice = random.choice(choices)
    _last_type = choice
    return choice


def pick_duration_hours():
    return random.choice(DURATION_HOURS_OPTIONS)


def build_metadata(sound_type, hours):
    tpl = TEMPLATES[sound_type]
    title = random.choice(tpl["titles"]).format(hours=hours)
    description = DESCRIPTION_TEMPLATE.format(
        title_line=title,
        tagline=CHANNEL_TAGLINE,
        hours=hours,
        display_name_lower=tpl["display_name"].lower(),
        tag_hash=sound_type.replace("_", ""),
    )
    return {
        "title": title,
        "description": description,
        "tags": tpl["tags"],
        "display_name": tpl["display_name"],
    }
