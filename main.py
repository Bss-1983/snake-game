from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import random

app = FastAPI()

# CORS (Cross-Origin Resource Sharing) middleware to allow the frontend to communicate with the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# --- Game State ---
# In a real application, you might use a database or a more robust in-memory store
game_state = {
    "snake": [(5, 5)],
    "food": (10, 10),
    "direction": "RIGHT",
    "score": 0,
    "is_game_over": False,
    "board_size": 20
}

high_scores = []

# --- Game Logic ---

def reset_game():
    """Resets the game to its initial state."""
    global game_state
    game_state = {
        "snake": [(5, 5)],
        "food": (random.randint(0, game_state["board_size"] - 1), random.randint(0, game_state["board_size"] - 1)),
        "direction": "RIGHT",
        "score": 0,
        "is_game_over": False,
        "board_size": 20
    }

def move_snake():
    """Moves the snake and handles game logic like eating food and collisions."""
    if game_state["is_game_over"]:
        return

    head_x, head_y = game_state["snake"][0]
    direction = game_state["direction"]

    if direction == "UP":
        head_y -= 1
    elif direction == "DOWN":
        head_y += 1
    elif direction == "LEFT":
        head_x -= 1
    elif direction == "RIGHT":
        head_x += 1

    new_head = (head_x, head_y)

    # Collision with walls
    if (head_x < 0 or head_x >= game_state["board_size"] or
            head_y < 0 or head_y >= game_state["board_size"]):
        game_state["is_game_over"] = True
        return

    # Collision with self
    if new_head in game_state["snake"]:
        game_state["is_game_over"] = True
        return

    game_state["snake"].insert(0, new_head)

    # Check for food
    if new_head == game_state["food"]:
        game_state["score"] += 1
        # Place new food
        game_state["food"] = (random.randint(0, game_state["board_size"] - 1), random.randint(0, game_state["board_size"] - 1))
    else:
        game_state["snake"].pop()


# --- API Endpoints ---

@app.get("/game/state")
def get_game_state():
    """Returns the current state of the game."""
    return game_state

@app.post("/game/start")
def start_game():
    """Starts a new game."""
    reset_game()
    return {"message": "New game started"}

@app.post("/game/move")
def update_direction(new_direction: dict):
    """Updates the snake's direction."""
    direction = new_direction.get("direction")
    if direction and direction in ["UP", "DOWN", "LEFT", "RIGHT"]:
        # Prevent the snake from reversing on itself
        current_direction = game_state["direction"]
        if (direction == "UP" and current_direction != "DOWN") or \
           (direction == "DOWN" and current_direction != "UP") or \
           (direction == "LEFT" and current_direction != "RIGHT") or \
           (direction == "RIGHT" and current_direction != "LEFT"):
            game_state["direction"] = direction
    move_snake()
    return game_state

@app.get("/scores")
def get_high_scores():
    """Returns the list of high scores."""
    return {"high_scores": sorted(high_scores, reverse=True)[:5]} # Return top 5

@app.post("/scores")
def submit_score(score_data: dict):
    """Submits a new score."""
    score = score_data.get("score")
    if score is not None:
        high_scores.append(score)
    return {"message": "Score submitted"}

if __name__ == "__main__":
    import uvicorn
    reset_game() # Initialize the game state
    uvicorn.run(app, host="0.0.0.0", port=8000)
