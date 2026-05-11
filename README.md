# 29 Card Game (Django + Templates)

Beginner-friendly Nepali style 29 card game web app:
- 4 players (You + 3 bots), team mode (P0+P2 vs P1+P3)
- 32 cards (7 to Ace)
- Bidding (17-29), trump selection, trick play, and scoring
- Mobile-first UI with playable card highlighting
- English/Nepali language toggle
- Restart round button and match score tracking

## Tech Stack
- Backend: Django
- Frontend: Django templates + vanilla JavaScript + CSS

## Project Structure
- `game29_project/` Django config
- `game/engine/cards.py` deck/rank/point logic
- `game/engine/rules.py` bidding, legal moves, trick winner, scoring
- `game/engine/ai.py` bot decision logic
- `game/views.py` JSON endpoints and session-based state
- `templates/game/index.html` UI layout
- `static/game/css/style.css` responsive styles
- `static/game/js/app.js` frontend rendering/actions
- `game/realtime/` websocket-ready scaffold placeholders

## Setup Instructions
1. Open terminal in project folder:
   - `cd c:\\Users\\ajaya\\OneDrive\\Desktop\\29game`
2. Install dependencies:
   - `python -m pip install -r requirements.txt`
3. Run migrations:
   - `python manage.py makemigrations`
   - `python manage.py migrate`
4. Start server:
   - `python manage.py runserver`
5. Open browser:
   - [http://127.0.0.1:8000/](http://127.0.0.1:8000/)

## How to Play
1. Bidding phase starts.
2. On your turn, bid from 17-29 or pass.
3. Winning bidder selects trump suit.
4. During trick phase, click a highlighted card to play.
5. You must follow lead suit if possible.
6. After 8 tricks, contract success/fail is calculated and match score updates.

## Rule Notes Implemented
- Card points: `J=3`, `9=2`, `A=1`, `10=1`, others `0`
- Rank power for trick wins: `J > 9 > A > 10 > K > Q > 8 > 7`
- Last trick adds +1 point to support 29 max contract
- Contract evaluated against bidder team round points

## Multiplayer-ready Note
`game/realtime/` includes placeholders for future Django Channels integration. You can later replace these stubs with real websocket consumers and room management.

## Testing
- Run tests:
  - `python manage.py test`
