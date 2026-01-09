# AI Referee: Rock-Paper-Scissors-Plus

A conversational game referee agent built with Python and the Google Gen AI SDK.

## Design Architecture

This solution follows a **Tool-Use (Function Calling)** architecture to separate conversational intent from strict game logic.

### 1. State Model (`GameEngine` class)
State is **not** stored in the LLM's context window. Instead, a persistent Python object (`GameEngine`) tracks:
- `rounds_played`, `user_score`, `bot_score`
- `user_bomb_used`, `bot_bomb_used` (Booleans to enforce the "once per game" rule)
- `game_over` flag

### 2. Agent Logic (Google Gen AI)
- **Model:** Gemini 1.5 Flash Lite.
- **System Instruction:** Acts as the persona layer. It understands natural language (intent) and translates it into tool arguments.
- **Tools:** `play_round_tool(user_move)` acts as the single source of truth for the game. It validates the move, applies the game rules (including the bot’s move), updates state, and returns a structured JSON response for the agent to render.

### 3. Trade-offs & Decisions

- **Bot Move Generation:** The bot’s move is generated inside the Python game logic rather than by the LLM. This avoids any possibility of the model biasing outcomes in its favor and keeps the game behavior deterministic and testable.


## How to Run
1. Install dependencies: `pip install google-generativeai`
2. Set API Key: `export GOOGLE_API_KEY="key"`
3. Run: `python game_agent.py`