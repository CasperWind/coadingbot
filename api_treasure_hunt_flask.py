#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API Treasure Hunt (Flask – single file)
========================================
A small "API escape room" for Coding Pirates, where students learn GET, POST, PUT and DELETE.

Running:
  1) Install dependencies:  pip install flask flask-cors
  2) Start the server:      python api_treasure_hunt_flask.py
  3) API runs on http://127.0.0.1:5000

Each group/team must send a header in ALL requests:
    X-Crew-Id: <a-short-team-name>
"""
from __future__ import annotations
from flask import Flask, request, jsonify
from flask_cors import CORS
from dataclasses import dataclass, field
from typing import Dict
from datetime import datetime

app = Flask(__name__)
CORS(app)

# ---------------------------
# CONFIGURATION / PUZZLES
# ---------------------------
TREASURE_CODEWORD = "BLACKPEARL"            # Final codeword after DELETE /curse
LOGBOOK_SECRET_BASE64 = "cnVt"              # base64("rum") the danish word for "room"
INITIAL_COORDS = "57,-10"                   # Just decoration – can be changed
WELCOME_TEXT = (
    "Ahoy, pirates! Use the correct HTTP methods to find the treasure. "
    "Remember the header 'X-Crew-Id' in all requests. Start with GET /map."
)

# ---------------------------
# SIMPLE IN-MEMORY STATE
# ---------------------------
@dataclass
class CrewState:
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    found_map: bool = False
    logbook_open: bool = False
    ship_status: str = "broken"  # "broken" or "fixed"
    curse_active: bool = True
    treasure_unlocked: bool = False
    score: int = 0  

crews: Dict[str, CrewState] = {}

# ---------------------------
# HELPERS
# ---------------------------

def get_crew_id() -> str | None:
    crew_id = request.headers.get("X-Crew-Id")
    if crew_id:
        crew_id = crew_id.strip()
    return crew_id or None


def get_or_create_crew(crew_id: str) -> CrewState:
    if crew_id not in crews:
        crews[crew_id] = CrewState()
    return crews[crew_id]


def require_crew(func):
    # Decorator to ensure X-Crew-Id
    from functools import wraps

    @wraps(func)
    def wrapper(*args, **kwargs):
        crew_id = get_crew_id()
        if not crew_id:
            return (
                jsonify({
                    "error": "Missing X-Crew-Id in header.",
                    "how": "Add e.g. 'X-Crew-Id: mycrew' to all requests.",
                    "next": "Try GET /map with the header."
                }),
                400,
            )
        request.crew_id = crew_id  # type: ignore[attr-defined]
        request.crew_state = get_or_create_crew(crew_id)  # type: ignore[attr-defined]
        return func(*args, **kwargs)

    return wrapper


# ---------------------------
# ROUTES
# ---------------------------
@app.get("/")
@require_crew
def root():
    return jsonify({
        "message": WELCOME_TEXT,
        "yourCrew": request.crew_id,
        "endpoints": [
            "GET /map",
            "POST /logbook {pirateName, secret}",
            "GET /ship",
            "PUT /ship {status:'fixed'}",
            "GET /curse",
            "DELETE /curse",
            "GET /treasure",
            "POST /treasure {codeword}",
            "GET /state",
            "GET /hint",
            "POST /reset_all"
        ],
    })


@app.get("/map")
@require_crew
def get_map():
    cs: CrewState = request.crew_state  # type: ignore[attr-defined]
    if not cs.found_map:
        cs.score += 1
    cs.found_map = True
    return jsonify({
        "ok": True,
        "title": "The Crumpled Map",
        "message": (
            "You find a crumpled map in the captain's cabin. On the back it says: "
            "'Find the logbook and give me the secret!'."
        ),
        "hint": "The secret code to the logbook is base64 for the word 'rum'.",
        "example": "secret_example: CODEWORD",
        "next": "POST /logbook",
    })


@app.post("/logbook")
@require_crew
def open_logbook():
    cs: CrewState = request.crew_state  # type: ignore[attr-defined]
    # Progression check
    if not cs.found_map:
        return jsonify({
            "ok": False,
            "error": "You haven't found the map yet.",
            "tip": "Start with GET /map.",
        }), 409

    data = request.get_json(silent=True) or {}
    pirate = (data.get("pirateName") or "").strip()
    secret = (data.get("secret") or "").strip()

    if not pirate or not secret:
        return jsonify({
            "ok": False,
            "error": "POST-body must contain 'pirateName' and 'secret'.",
            "example": {"pirateName": "Ada", "secret": "CODEWORD"},
        }), 400

    if secret != LOGBOOK_SECRET_BASE64:
        return jsonify({
            "ok": False,
            "error": "Wrong secret! An octopus is laughing at you…",
            "hint": "base64('rum')",
        }), 403

    if not cs.logbook_open:
        cs.score += 1
    cs.logbook_open = True
    return jsonify({
        "ok": True,
        "title": "The Ship's Logbook",
        "message": f"Welcome, Captain {pirate}! The logbook creaks open.",
        "coords": INITIAL_COORDS,
        "ship": {"status": cs.ship_status, "endpoint": "/ship"},
        "riddle": "The ship is broken. Use PUT /ship and set status to 'fixed'.",
        "next": "PUT /ship",
    })


@app.get("/ship")
@require_crew
def get_ship():
    cs: CrewState = request.crew_state  # type: ignore[attr-defined]
    return jsonify({
        "ok": True,
        "ship": {"status": cs.ship_status},
        "hint": "Update with PUT /ship and body {\"status\":\"fixed\"} to repair.",
    })


@app.put("/ship")
@require_crew
def put_ship():
    cs: CrewState = request.crew_state  # type: ignore[attr-defined]

    if not cs.logbook_open:
        return jsonify({
            "ok": False,
            "error": "The logbook is still closed.",
            "tip": "POST /logbook first.",
        }), 409

    data = request.get_json(silent=True) or {}
    status = (data.get("status") or "").strip().lower()

    if status != "fixed":
        return jsonify({
            "ok": False,
            "error": "Wrong status. You need to fix the ship!",
        }), 400

    if cs.ship_status != "fixed":
        cs.score += 1
    cs.ship_status = "fixed"
    return jsonify({
        "ok": True,
        "ship": {"status": cs.ship_status},
        "message": "The ship is repaired! But an old curse still lingers…",
        "next": "DELETE /curse",
    })


@app.get("/curse")
@require_crew
def get_curse():
    cs: CrewState = request.crew_state  # type: ignore[attr-defined]
    return jsonify({
        "ok": True,
        "curse": {"active": cs.curse_active},
        "hint": "Remove the curse with DELETE /curse.",
    })


@app.delete("/curse")
@require_crew
def delete_curse():
    cs: CrewState = request.crew_state  # type: ignore[attr-defined]

    if cs.ship_status != "fixed":
        return jsonify({
            "ok": False,
            "error": "The ship is still leaking! Repair it first (PUT /ship).",
        }), 409

    if not cs.curse_active:
        return jsonify({
            "ok": True,
            "message": "The curse is already broken.",
            "codeword": TREASURE_CODEWORD,
            "next": "POST /treasure",
        })

    cs.score += 1
    cs.curse_active = False
    return jsonify({
        "ok": True,
        "title": "The Curse Breaks",
        "message": "A mysterious gust of wind! The curse is gone.",
        "codeword": TREASURE_CODEWORD,
        "next": "POST /treasure",
    })


@app.get("/treasure")
@require_crew
def get_treasure_info():
    return jsonify({
        "ok": True,
        "message": "Send POST /treasure with the code from the last step to open the chest.",
    })


@app.post("/treasure")
@require_crew
def post_treasure():
    cs: CrewState = request.crew_state  # type: ignore[attr-defined]

    data = request.get_json(silent=True) or {}
    code = (data.get("codeword") or "").strip().upper()

    # Progression gates
    if not cs.found_map:
        return jsonify({"ok": False, "error": "You're missing the map (GET /map)."}), 409
    if not cs.logbook_open:
        return jsonify({"ok": False, "error": "Open the logbook (POST /logbook)."}), 409
    if cs.ship_status != "fixed":
        return jsonify({"ok": False, "error": "Repair the ship (PUT /ship)."}), 409
    if cs.curse_active:
        return jsonify({"ok": False, "error": "Break the curse (DELETE /curse)."}), 409

    if code != TREASURE_CODEWORD:
        return jsonify({
            "ok": False,
            "error": "Wrong codeword for the chest!",
            "hint": "Try removing the curse again to get the codeword.",
        }), 403

    if not cs.treasure_unlocked:
        cs.score += 1
    cs.treasure_unlocked = True
    return jsonify({
        "ok": True,
        "title": "The Treasure Chest Opens!",
        "treasure": {
            "gold_coins": 999,
            "gems": ["ruby", "emerald", "sapphire"],
            "badge": "🏴‍☠️ API-Certified Pirate",
        },
        "message": "Congratulations! You've mastered GET, POST, PUT and DELETE.",
        "next": "Check your progression at GET /state or start over with POST /reset_all.",
    })


@app.get("/state")
@require_crew
def get_state():
    cs: CrewState = request.crew_state  # type: ignore[attr-defined]
    return jsonify({
        "ok": True,
        "crew": request.crew_id,
        "state": {
            "found_map": cs.found_map,
            "logbook_open": cs.logbook_open,
            "ship_status": cs.ship_status,
            "curse_active": cs.curse_active,
            "treasure_unlocked": cs.treasure_unlocked,
            "created_at": cs.created_at,
            "score": cs.score,
        }
    })


@app.post("/reset_all")
def reset_all():
    data = request.get_json(silent=True) or {}
    password = (data.get("password") or "").strip()
    if password != "pirate123":
        return jsonify({
            "ok": False,
            "error": "Wrong password for reset all.",
            "tip": "Contact the captain for access.",
        }), 403
    crews.clear()
    return jsonify({
        "ok": True,
        "message": "All team progression and data has been deleted.",
        "next": "Start again with GET /map",
    })


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/scoreboard")
def scoreboard():
    # List of dicts: [{crew: name, score: int}, ...]
    board = [
        {"crew": crew, "score": state.score}
        for crew, state in crews.items()
    ]
    board.sort(key=lambda x: x["score"], reverse=True)
    return jsonify({
        "ok": True,
        "scoreboard": board,
        "updated": datetime.utcnow().isoformat() + "Z"
    })


@app.get("/hint")
@require_crew
def get_hint():
    cs: CrewState = request.crew_state  # type: ignore[attr-defined]
    
    # Lose 1 point for getting a hint
    cs.score = max(0, cs.score - 1)
    
    # Figure out where the team is in the progression
    if not cs.found_map:
        hint_text = "Start by finding the map! Use GET /map"
        next_step = "GET /map"
    elif not cs.logbook_open:
        hint_text = (
            "You need to open the logbook with POST /logbook. "
            "Remember: the secret is base64 for the word 'rum'. "
            "Use an online base64 encoder to find the code."
        )
        next_step = "POST /logbook with {\"pirateName\":\"...\", \"secret\":\"TheCode\"}"
    elif cs.ship_status != "fixed":
        hint_text = (
            "The ship needs to be repaired! Use PUT /ship and send "
            "{\"status\":\"fixed\"} in the body (lowercase)."
        )
        next_step = "PUT /ship with {\"status\":\"fixed\"}"
    elif cs.curse_active:
        hint_text = (
            "The curse must be removed! Use DELETE /curse. "
            "When it's gone, you'll get the codeword for the treasure."
        )
        next_step = "DELETE /curse"
    elif not cs.treasure_unlocked:
        hint_text = (
            "Now you need to open the treasure! Use POST /treasure with "
            "the codeword you got when you removed the curse. "
            "The codeword is: BLACKPEARL (uppercase)."
        )
        next_step = "POST /treasure with {\"codeword\":\"BLACKPEARL\"}"
    else:
        hint_text = "You've already found the treasure! Congratulations! 🏴‍☠️"
        next_step = "Check your score at GET /state"
    
    return jsonify({
        "ok": True,
        "hint": hint_text,
        "next": next_step,
        "penalty": "You lost 1 point for this hint!",
        "current_score": cs.score,
        "tip": "Try to solve the challenges yourself first - it gives more learning!"
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
