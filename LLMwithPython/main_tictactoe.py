import json
from ollama import Client

# 1. Connect to your classroom Ollama server
SERVER_URL = "http://10.79.172.101:11434"
MODEL_NAME = "llama3.2:3b"
client = Client(host=SERVER_URL)

# 2. Force the AI to return a move index and a comment
MOVE_SCHEMA = {
    "type": "object",
    "properties": {
        "move": {"type": "integer"},
        "comment": {"type": "string"},
    },
    "required": ["move", "comment"],
}

# Board positions 0-8 (empty spaces show their index number so the AI can "see" them)
board = [str(i) for i in range(9)]


def print_board():
  print("\n")
  print(f" {board[0]} | {board[1]} | {board[2]} ")
  print("---+---+---")
  print(f" {board[3]} | {board[4]} | {board[5]} ")
  print("---+---+---")
  print(f" {board[6]} | {board[7]} | {board[8]} ")
  print("\n")


def check_winner(player):
  win_combos = [
      (0, 1, 2),
      (3, 4, 5),
      (6, 7, 8),  # Rows
      (0, 3, 6),
      (1, 4, 7),
      (2, 5, 8),  # Columns
      (0, 4, 8),
      (2, 4, 6),  # Diagonals
  ]
  return any(
      board[a] == board[b] == board[c] == player for a, b, c in win_combos
  )


def is_board_full():
  return all(spot in ["X", "O"] for spot in board)


def get_ai_move():
  available = [i for i, spot in enumerate(board) if spot not in ["X", "O"]]

  system_prompt = (
      "You are a competitive, playful Tic-Tac-Toe AI playing as 'O' against human 'X'. "
      "Analyze the board, try to win or block 'X', and pick a valid empty spot number. "
      "Include a short, fun 1-sentence comment."
  )

  messages = [
      {"role": "system", "content": system_prompt},
      {
          "role": "user",
          "content": (
              f"Current board:\n"
              f"{board[0]} | {board[1]} | {board[2]}\n"
              f"{board[3]} | {board[4]} | {board[5]}\n"
              f"{board[6]} | {board[7]} | {board[8]}\n"
              f"Available valid numbers: {available}. Pick your move!"
          ),
      },
  ]

  # Validation loop: retry up to 3 times if the AI picks an invalid spot
  for attempt in range(3):
    response = client.chat(
        model=MODEL_NAME,
        messages=messages,
        format=MOVE_SCHEMA,
    )
    data = json.loads(response.message.content)
    move = data["move"]

    if move in available:
      return move, data["comment"]

    # Tell the AI it made an illegal move and force it to try again
    messages.append({"role": "assistant", "content": response.message.content})
    messages.append({
        "role": "user",
        "content": (
            f"Spot {move} is already taken or invalid! Choose ONLY from"
            f" {available}."
        ),
    })

  # Fallback if the AI fails 3 times: pick the first available spot
  return available[0], "My circuits glitched—I'll just take this spot!"


# 3. Main Game Loop
print("=== TIC-TAC-TOE VS. OLLAMA ===")
print("You are X. The AI is O. Enter a number (0-8) to place your mark.")

while True:
  print_board()

  # Human Turn
  try:
    human_move = int(input("Your move (0-8): "))
    if human_move < 0 or human_move > 8 or board[human_move] in ["X", "O"]:
      print("Invalid spot! Pick an open number shown on the board.")
      continue
  except ValueError:
    print("Please enter a number between 0 and 8.")
    continue

  board[human_move] = "X"

  if check_winner("X"):
    print_board()
    print("YOU WIN! You outsmarted the AI!")
    break
  if is_board_full():
    print_board()
    print("IT'S A TIE!")
    break

  # AI Turn
  print("AI is thinking...")
  ai_move, comment = get_ai_move()
  board[ai_move] = "O"
  print(f"AI chose spot {ai_move}: \"{comment}\"")

  if check_winner("O"):
    print_board()
    print("AI WINS! Better luck next time.")
    break
  if is_board_full():
    print_board()
    print("IT'S A TIE!")
    break
