import json
from ollama import Client

# 1. Connect to your classroom Ollama server
SERVER_URL = "http://10.79.172.101:11434"
MODEL_NAME = "llama3.2:3b"
client = Client(host=SERVER_URL)

# 2. Define the JSON structure the AI must follow every turn
GAME_SCHEMA = {
    "type": "object",
    "properties": {
        "story": {"type": "string"},
        "choices": {
            "type": "array",
            "items": {"type": "string"},
        },
        "health_change": {"type": "integer"},
        "new_item": {"type": "string"},
        "is_victory": {"type": "boolean"},
    },
    "required": [
        "story",
        "choices",
        "health_change",
        "new_item",
        "is_victory",
    ],
}

# 3. Initialize player state & conversation memory
health = 100
inventory = ["Flashlight"]

system_prompt = """
You are the Game Master for a thrilling sci-fi text adventure game.
Keep each scene vivid but short (3-4 sentences).
Always provide exactly 3 distinct action choices for the player.
Set health_change to a negative number if the player takes damage, a positive number if they heal, or 0 if nothing happens.
Set new_item to the name of an item if they find one, or "" if they do not.
Set is_victory to true only if the player successfully completes the mission.
Respond strictly in JSON matching the requested schema.
"""

messages = [
    {"role": "system", "content": system_prompt},
    {
        "role": "user",
        "content": (
            "Start the adventure! I just woke up inside a drifting space"
            " station."
        ),
    },
]

print("=== SPACE STATION ESCAPE ===")
print("Type 1, 2, or 3 to choose an action (or 'quit' to exit).\n")

# 4. Main Game Loop
while health > 0:
  print("Thinking...")

  response = client.chat(
      model=MODEL_NAME,
      messages=messages,
      format=GAME_SCHEMA,  # Forces Ollama to return valid JSON matching our schema
  )

  # Parse the JSON string into a Python dictionary
  raw_json = response.message.content
  turn_data = json.loads(raw_json)

  # Save the AI's response so it remembers what happened
  messages.append({"role": "assistant", "content": raw_json})

  # Update player state
  health += turn_data["health_change"]
  if turn_data["new_item"]:
    inventory.append(turn_data["new_item"])

  # Display the scene and current stats
  print("\n" + "=" * 50)
  print(turn_data["story"])
  print("-" * 50)

  if turn_data["health_change"] != 0:
    print(f"Health Change: {turn_data['health_change']:+d}")
  if turn_data["new_item"]:
    print(f"Item Found: {turn_data['new_item']}")

  print(f"HP: {health} | Inventory: {inventory}")
  print("=" * 50)

  # Check Win / Loss conditions
  if health <= 0:
    print("\nGAME OVER! Your health dropped to 0.")
    break
  if turn_data["is_victory"]:
    print("\nCONGRATULATIONS! You escaped the station and won the game!")
    break

  # Display choices
  choices = turn_data["choices"]
  for i, choice in enumerate(choices, start=1):
    print(f"{i}. {choice}")

  # Get and validate user input
  user_input = input("\nYour choice: ").strip().lower()
  if user_input == "quit":
    print("Thanks for playing!")
    break

  if user_input in ["1", "2", "3"] and int(user_input) <= len(choices):
    chosen_action = choices[int(user_input) - 1]
  else:
    print("Invalid number—treating your input as a custom action!")
    chosen_action = user_input

  # Send the player's decision and updated stats back to the AI
  next_prompt = (
      f"I choose: '{chosen_action}'. "
      f"(Current HP: {health}, Current Inventory: {inventory})"
  )
  messages.append({"role": "user", "content": next_prompt})
