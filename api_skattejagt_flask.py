#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API Skattejagt (Flask – én fil)
================================
Et lille "API escape room" til Coding Pirates, hvor eleverne lærer GET, POST, PUT og DELETE.

Kørsel:
  1) Installer afhængigheder:  pip install flask flask-cors
  2) Start serveren:          python api_skattejagt_flask.py
  3) API'et kører på http://127.0.0.1:5000

Hver gruppe/team skal sende en header i ALLE kald:
    X-Crew-Id: <et-kort-holdnavn>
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
# KONFIGURATION / PUZZLES
# ---------------------------
TREASURE_CODEWORD = "BLACKPEARL"            # Endeligt kodeord efter DELETE /curse
LOGBOOK_SECRET_BASE64 = "cnVt"              # base64("rum")
INITIAL_COORDS = "57,-10"                   # Bare pynt – kan ændres
WELCOME_TEXT = (
    "Ahoy, pirater! Brug de rigtige HTTP-metoder for at finde skatten. "
    "Husk headeren 'X-Crew-Id' i alle kald. Start med GET /map."
)

# ---------------------------
# SIMPEL IN-MEMORY STATE
# ---------------------------
@dataclass
class CrewState:
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    found_map: bool = False
    logbook_open: bool = False
    ship_status: str = "broken"  # "broken" eller "fixed"
    curse_active: bool = True
    treasure_unlocked: bool = False
    score: int = 0  

crews: Dict[str, CrewState] = {}

# ---------------------------
# HJÆLPERE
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
    # Decorator til at sikre X-Crew-Id
    from functools import wraps

    @wraps(func)
    def wrapper(*args, **kwargs):
        crew_id = get_crew_id()
        if not crew_id:
            return (
                jsonify({
                    "error": "Mangler X-Crew-Id i headeren.",
                    "how": "Tilføj fx 'X-Crew-Id: mycrew' til alle kald.",
                    "next": "Prøv GET /map med headeren."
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
            "POST /reset"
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
        "title": "Det krøllede kort",
        "message": (
            "Du finder et krøllet kort i kaptajnens kajute. På bagsiden står der: "
            "'Find logbogen og giv mig hemmeligheden!'."
        ),
        "hint": "Den hemmelige kode til logbogen er base64 for ordet 'rum'.",
        "example": "secret_example: KODEORD",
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
            "error": "Du har ikke fundet kortet endnu.",
            "tip": "Start med GET /map.",
        }), 409

    data = request.get_json(silent=True) or {}
    pirate = (data.get("pirateName") or "").strip()
    secret = (data.get("secret") or "").strip()

    if not pirate or not secret:
        return jsonify({
            "ok": False,
            "error": "POST-body skal indeholde 'pirateName' og 'secret'.",
            "example": {"pirateName": "Ada", "secret": "KODEORD"},
        }), 400

    if secret != LOGBOOK_SECRET_BASE64:
        return jsonify({
            "ok": False,
            "error": "Forkert hemmelighed! En blæksprutte griner af dig…",
            "hint": "base64('rum')",
        }), 403

    if not cs.logbook_open:
        cs.score += 1
    cs.logbook_open = True
    return jsonify({
        "ok": True,
        "title": "Skibets logbog",
        "message": f"Velkommen, kaptajn {pirate}! Logbogen knirker op.",
        "coords": INITIAL_COORDS,
        "ship": {"status": cs.ship_status, "endpoint": "/ship"},
        "riddle": "Skibet er i stykker. Brug PUT /ship og sæt status til 'fixed'.",
        "next": "PUT /ship",
    })


@app.get("/ship")
@require_crew
def get_ship():
    cs: CrewState = request.crew_state  # type: ignore[attr-defined]
    return jsonify({
        "ok": True,
        "ship": {"status": cs.ship_status},
        "hint": "Opdater med PUT /ship og body {\"status\":\"fixed\"} for at reparere.",
    })


@app.put("/ship")
@require_crew
def put_ship():
    cs: CrewState = request.crew_state  # type: ignore[attr-defined]

    if not cs.logbook_open:
        return jsonify({
            "ok": False,
            "error": "Logbogen er stadig lukket.",
            "tip": "POST /logbook først.",
        }), 409

    data = request.get_json(silent=True) or {}
    status = (data.get("status") or "").strip().lower()

    if status != "fixed":
        return jsonify({
            "ok": False,
            "error": "Forkert status. I skal fixe skibet!",
        }), 400

    if cs.ship_status != "fixed":
        cs.score += 1
    cs.ship_status = "fixed"
    return jsonify({
        "ok": True,
        "ship": {"status": cs.ship_status},
        "message": "Skibet er repareret! Men en gammel forbandelse hviler stadig…",
        "next": "DELETE /curse",
    })


@app.get("/curse")
@require_crew
def get_curse():
    cs: CrewState = request.crew_state  # type: ignore[attr-defined]
    return jsonify({
        "ok": True,
        "curse": {"active": cs.curse_active},
        "hint": "Fjern forbandelsen med DELETE /curse.",
    })


@app.delete("/curse")
@require_crew
def delete_curse():
    cs: CrewState = request.crew_state  # type: ignore[attr-defined]

    if cs.ship_status != "fixed":
        return jsonify({
            "ok": False,
            "error": "Skibet er stadig utæt! Reparer det først (PUT /ship).",
        }), 409

    if not cs.curse_active:
        return jsonify({
            "ok": True,
            "message": "Forbandelsen er allerede brudt.",
            "codeword": TREASURE_CODEWORD,
            "next": "POST /treasure",
        })

    cs.score += 1
    cs.curse_active = False
    return jsonify({
        "ok": True,
        "title": "Forbandelsen brydes",
        "message": "Et mystisk vindpust! Forbandelsen er væk.",
        "codeword": TREASURE_CODEWORD,
        "next": "POST /treasure",
    })


@app.get("/treasure")
@require_crew
def get_treasure_info():
    return jsonify({
        "ok": True,
        "message": "Send POST /treasure med koden fra sidste step for at åbne kisten.",
    })


@app.post("/treasure")
@require_crew
def post_treasure():
    cs: CrewState = request.crew_state  # type: ignore[attr-defined]

    data = request.get_json(silent=True) or {}
    code = (data.get("codeword") or "").strip().upper()

    # Progression gates
    if not cs.found_map:
        return jsonify({"ok": False, "error": "Du mangler kortet (GET /map)."}), 409
    if not cs.logbook_open:
        return jsonify({"ok": False, "error": "Åbn logbogen (POST /logbook)."}), 409
    if cs.ship_status != "fixed":
        return jsonify({"ok": False, "error": "Reparer skibet (PUT /ship)."}), 409
    if cs.curse_active:
        return jsonify({"ok": False, "error": "Bryd forbandelsen (DELETE /curse)."}), 409

    if code != TREASURE_CODEWORD:
        return jsonify({
            "ok": False,
            "error": "Forkert kodeord til kisten!",
            "hint": "Prøv at fjerne forbandelsen igen for at få kodeordet.",
        }), 403

    if not cs.treasure_unlocked:
        cs.score += 1
    cs.treasure_unlocked = True
    return jsonify({
        "ok": True,
        "title": "Skattekisten åbnes!",
        "treasure": {
            "gold_coins": 999,
            "gems": ["rubin", "smaragd", "safir"],
            "badge": "🏴‍☠️ API-Certificeret Pirat",
        },
        "message": "Tillykke! I har mestret GET, POST, PUT og DELETE.",
        "next": "Se jeres progression på GET /state eller start forfra med POST /reset.",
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
    if password != "pirat123":
        return jsonify({
            "ok": False,
            "error": "Forkert password til reset af alle.",
            "tip": "Kontakt kaptajnen for adgang.",
        }), 403
    crews.clear()
    return jsonify({
        "ok": True,
        "message": "Alle holds progression og data er slettet.",
        "next": "Start igen med GET /map",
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
    
    # Mister 1 point for at få et hint
    cs.score = max(0, cs.score - 1)
    
    # Find ud af hvor holdet er i progressionen
    if not cs.found_map:
        hint_text = "Start med at finde kortet! Brug GET /map"
        next_step = "GET /map"
    elif not cs.logbook_open:
        hint_text = (
            "Du skal åbne logbogen med POST /logbook. "
            "Husk: hemmeligheden er base64 for ordet 'rum'. "
            "Brug en online base64 encoder til at finde koden."
        )
        next_step = "POST /logbook med {\"pirateName\":\"...\", \"secret\":\"Koden\"}"
    elif cs.ship_status != "fixed":
        hint_text = (
            "Skibet skal repareres! Brug PUT /ship og send "
            "{\"status\":\"fixed\"} i body (små bogstaver)."
        )
        next_step = "PUT /ship med {\"status\":\"fixed\"}"
    elif cs.curse_active:
        hint_text = (
            "Forbandelsen skal fjernes! Brug DELETE /curse. "
            "Når den er væk, får I kodeordet til skatten."
        )
        next_step = "DELETE /curse"
    elif not cs.treasure_unlocked:
        hint_text = (
            "Nu skal I åbne skatten! Brug POST /treasure med "
            "kodeordet I fik da I fjernede forbandelsen. "
            "Kodeordet er: BLACKPEARL (store bogstaver)."
        )
        next_step = "POST /treasure med {\"codeword\":\"BLACKPEARL\"}"
    else:
        hint_text = "I har allerede fundet skatten! Tillykke! 🏴‍☠️"
        next_step = "Se jeres score på GET /state"
    
    return jsonify({
        "ok": True,
        "hint": hint_text,
        "next": next_step,
        "penalty": "Du har mistet 1 point for dette hint!",
        "current_score": cs.score,
        "tip": "Prøv at løse opgaverne selv først - det giver mere læring!"
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
