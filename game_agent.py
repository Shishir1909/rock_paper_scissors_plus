import os
import random
from google import genai
from google.genai import types

# Configuration
# Replace with your key
API_KEY = os.environ["GOOGLE_API_KEY"]

# Initialize the new Client
client = genai.Client(api_key=API_KEY)

# State Model & Game Logic (Deterministic Layer)
class GameEngine:
    def __init__(self):
        self.user_score = 0
        self.bot_score = 0
        self.rounds_played = 0
        self.max_rounds = 3
        self.user_bomb_used = False
        self.bot_bomb_used = False
        self.game_over = False

    def get_bot_move(self):
        """Generates a valid bot move, respecting the 1-bomb limit."""
        choices = ["rock", "paper", "scissors"]
        if not self.bot_bomb_used:
            # 10% chance to use bomb if available
            if random.random() < 0.1: 
                return "bomb"
        return random.choice(choices)

    def resolve_round(self, user_move: str):
        """
        The core logic tool. 
        Validates move -> Generates Bot Move -> Decides Winner -> Updates State.
        """
        user_move = user_move.lower()
        
        # Validation
        valid_moves = ["rock", "paper", "scissors", "bomb"]
        if user_move not in valid_moves:
            return {"error": f"Invalid move '{user_move}'. Valid moves: {valid_moves}"}
        
        if user_move == "bomb" and self.user_bomb_used:
            return {"error": "You have already used your Bomb! Choose Rock, Paper, or Scissors."}
        
        if self.game_over:
            return {"error": "The game is already over. Please reset to play again."}

        # Execute Moves
        bot_move = self.get_bot_move()
        
        # Mark bombs as used
        if user_move == "bomb": self.user_bomb_used = True
        if bot_move == "bomb": self.bot_bomb_used = True

        # Determine Winner
        winner = None # None = Draw
        
        if user_move == bot_move:
            winner = "draw"
        elif user_move == "bomb":
            winner = "user" 
        elif bot_move == "bomb":
            winner = "bot"
        elif (user_move == "rock" and bot_move == "scissors") or \
             (user_move == "paper" and bot_move == "rock") or \
             (user_move == "scissors" and bot_move == "paper"):
            winner = "user"
        else:
            winner = "bot"

        # Update Score
        if winner == "user": self.user_score += 1
        if winner == "bot": self.bot_score += 1
        
        self.rounds_played += 1
        
        # Check Game End
        if self.rounds_played >= self.max_rounds:
            self.game_over = True
            final_result = "DRAW"
            if self.user_score > self.bot_score: final_result = "USER WINS GAME"
            elif self.bot_score > self.user_score: final_result = "BOT WINS GAME"
        else:
            final_result = "CONTINUE"

        return {
            "round": self.rounds_played,
            "user_move": user_move,
            "bot_move": bot_move,
            "round_winner": winner,
            "current_score": f"User: {self.user_score} | Bot: {self.bot_score}",
            "game_status": final_result,
            "moves_left": self.max_rounds - self.rounds_played
        }

# Initialize global game state
game = GameEngine()

# Define Tools
def play_round_tool(user_move: str):
    """
    Plays a single round. Call this when the user makes a valid move.
    """
    return game.resolve_round(user_move)

# Agent Setup
system_instruction = """
You are the AI Game Referee for "Rock-Paper-Scissors-Plus".
RULES: Best of 3. Moves: Rock, Paper, Scissors, Bomb (once per game).
Bomb beats everything except Bomb (draw).

YOUR JOB:
1. Explain rules briefly (max 5 lines).
2. Wait for user move.
3. CALL 'play_round_tool' with the user's move. DO NOT guess the result.
4. Narrate the result based on the tool output.
5. If tool says 'game_status' is WIN/LOSS, announce the final winner clearly.
"""

# Create the chat session with tools enabled
chat = client.chats.create(
    model="gemini-2.5-flash-lite",
    config=types.GenerateContentConfig(
        tools=[play_round_tool], # Pass the function directly
        system_instruction=system_instruction,
        temperature=0.7
    )
)

# Main Loop ---
def run_chat():
    print("--- AI REFEREE INITIALIZED (v2.0) ---")
    print("(Type 'quit' to exit)")
    
    # Trigger the intro
    try:
        response = chat.send_message("Let's start. Explain the rules.")
        print(f"\nReferee: {response.text}")
    except Exception as e:
        print(f"Connection Error: {e}")
        return

    while True:
        try:
            user_input = input("\nYou: ")
            if user_input.lower() in ['quit', 'exit']:
                break
            
            response = chat.send_message(user_input)
            
            if response.text:
                print(f"Referee: {response.text}")
            
            if game.game_over:
                print(f"\n--- GAME OVER ---\nFinal Score: User {game.user_score} - {game.bot_score} Bot")
                break
                
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    run_chat()