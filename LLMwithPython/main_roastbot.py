from ollama import Client

# 1. Connect to your classroom Ollama server
SERVER_URL = "http://10.79.172.101:11434"
MODEL_NAME = "llama3.2:3b"
client = Client(host=SERVER_URL)

# 2. Dictionary of Comedian Personas (Great for teaching key-value lookups!)
PERSONAS = {
    "1": {
        "name": "Chef Gordon",
        "style": (
            "an angry, dramatic celebrity chef who compares everything to raw,"
            " poorly cooked food"
        ),
    },
    "2": {
        "name": "Disappointed CS Teacher",
        "style": (
            "a tired computer science teacher who roasts things using coding"
            " metaphors, syntax errors, and O(n^2) jokes"
        ),
    },
    "3": {
        "name": "Shakespearean Villain",
        "style": (
            "a dramatic 16th-century playwright delivering poetic, over-the-top"
            " medieval insults"
        ),
    },
    "4": {
        "name": "Snobby Tech Bro",
        "style": (
            "a Silicon Valley startup founder who thinks everything is"
            " 'outdated' and needs AI and blockchain"
        ),
    },
}

SPICE_LEVELS = {
    "1": "Mild (playful teasing, lighthearted jokes)",
    "2": "Medium (clever sarcasm and witty burns)",
    "3": "Spicy (maximum comedic exaggeration, still PG-rated)",
}


def generate_roast(target, persona_style, spice_description):
  # Classroom safety guardrails keep the roasts fun and school-appropriate
  system_prompt = f"""
    You are a stand-up comedian performing in a high school classroom.
    Your persona: {persona_style}.
    Intensity level: {spice_description}.
    
    RULES:
    - Keep your roast short, punchy, and hilarious (3-4 sentences max).
    - Keep all jokes strictly PG-rated and school-appropriate.
    - Roast the user's habits, hobbies, outfits, or bad decisions—never use slurs, profanity, or genuinely cruel personal attacks.
    """

  messages = [
      {"role": "system", "content": system_prompt},
      {"role": "user", "content": f"Roast me based on this: {target}"},
  ]

  print("\n🔥 Incoming Roast:\n")

  # Stream the response word-by-word for better comedic timing
  stream = client.chat(
      model=MODEL_NAME,
      messages=messages,
      stream=True,
      options={"temperature": 0.8},  # Higher temperature = more creative jokes
  )

  for chunk in stream:
    print(chunk["message"]["content"], end="", flush=True)
  print("\n" + "-" * 50)


# 3. Main Program Loop
print("=== WELCOME TO THE AI ROAST ENGINE ===")

while True:
  print("\nChoose your comedian:")
  for key, info in PERSONAS.items():
    print(f"  {key}. {info['name']}")

  p_choice = input("Select persona (1-4, or 'quit'): ").strip().lower()
  if p_choice == "quit":
    print("Exiting the roast stage. Stay humble!")
    break
  if p_choice not in PERSONAS:
    print("Invalid choice—defaulting to Disappointed CS Teacher.")
    p_choice = "2"

  print("\nChoose spice level:")
  for key, desc in SPICE_LEVELS.items():
    print(f"  {key}. {desc}")

  s_choice = input("Select spice level (1-3): ").strip()
  if s_choice not in SPICE_LEVELS:
    s_choice = "2"

  target_info = input(
      "\nGive the AI something to roast (e.g., 'I still use light mode and"
      " name my variables x1, x2'):\n> "
  )

  generate_roast(
      target=target_info,
      persona_style=PERSONAS[p_choice]["style"],
      spice_description=SPICE_LEVELS[s_choice],
  )
