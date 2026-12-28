import ollama

def chat_with_gemma():
    # Make sure 'gemma3:4b' matches the model tag you downloaded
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

def analyze_image_with_gemma(image_path):
    stream = ollama.chat(
        model='llava',
        messages=[
            {
                'role': 'user',
                'content': 'What is inside this image? Describe its main subjects.',
                'images': [image_path] # Path to a local jpeg/png file
            }
        ],
        stream=True
    )
    
    # Iterate through the chunks as they arrive from Ollama
    for chunk in stream:
        print(chunk['message']['content'], end='', flush=True)
    
    print() # Prints a blank newline at the very end
    
if __name__ == "__main__":
   analyze_image_with_gemma('duke.png')
