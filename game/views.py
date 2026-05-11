import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt

from .engine.ai import run_bot_turns
from .engine.rules import (
    apply_bid,
    new_round,
    play_card,
    select_trump,
    serialize_for_client,
)

SESSION_KEY = "game29_state"


def _get_or_create_state(request):
    state = request.session.get(SESSION_KEY)
    if not state:
        state = new_round()
        run_bot_turns(state)
        request.session[SESSION_KEY] = state
    return state


def index(request):
    _get_or_create_state(request)
    return render(request, "game/index.html")


def game_state(request):
    state = _get_or_create_state(request)
    return JsonResponse({"ok": True, "state": serialize_for_client(state)})


@csrf_exempt
def restart_game(request):
    if request.method != "POST":
        return JsonResponse({"ok": False, "error": "POST required."}, status=405)
    existing = request.session.get(SESSION_KEY, {}).get("match_score", {"0": 0, "1": 0})
    state = new_round(existing_match_score=existing)
    run_bot_turns(state)
    request.session[SESSION_KEY] = state
    return JsonResponse({"ok": True, "state": serialize_for_client(state)})


@csrf_exempt
def game_action(request):
    if request.method != "POST":
        return JsonResponse({"ok": False, "error": "POST required."}, status=405)
    state = _get_or_create_state(request)
    payload = json.loads(request.body or "{}")
    action = payload.get("action")
    ok = False
    message = "Unknown action."

    if action == "bid":
        ok, message = apply_bid(state, "P0", bid_value=int(payload.get("value")), passed=False)
    elif action == "pass":
        ok, message = apply_bid(state, "P0", passed=True)
    elif action == "select_trump":
        ok, message = select_trump(state, "P0", payload.get("suit"))
    elif action == "play":
        ok, message = play_card(state, "P0", payload.get("card"))

    if ok:
        run_bot_turns(state)
        request.session[SESSION_KEY] = state
        return JsonResponse({"ok": True, "message": message, "state": serialize_for_client(state)})
    return JsonResponse({"ok": False, "error": message, "state": serialize_for_client(state)}, status=400)
