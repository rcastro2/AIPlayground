import ollama

def chat_with_gemma():
    # Make sure 'gemma3:1b' matches the model tag you downloaded
    response = ollama.chat(
        model='gemma3:1b',
        messages=[
            {
                'role': 'user',
                'content': 'What is HTML? Keep it short. Provide a basic example.',
            }
        ]
    )
    
    # Print the model's response text
    print(response['message']['content'])
    
def stream_from_gemma():
    stream = ollama.chat(
        model='gemma3:1b',
        messages=[{'role': 'user', 'content': 'What is CSS? Keep it short. Provide a basic example.'}],
        stream=True
    )
    
    # Iterate through chunks as they arrive from Ollama
    for chunk in stream:
        print(chunk['message']['content'], end='', flush=True)
    print() # Add a final newline
    
if __name__ == "__main__":
   stream_from_gemma()
