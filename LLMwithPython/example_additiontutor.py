import ollama
from random import randint

models =['qwen2.5:0.5b','gemma3:1b', 'gemma:2b']
  
def stream_from_gemma(model,content):
    stream = ollama.chat(
        model=model,
        messages=[{'role': 'user', 'content': content}],
        #options={'num_predict':15, 'temperature':0},
        options={'temperature':0.2},
        stream=True
    )
    
    # Iterate through chunks as they arrive from Ollama
    for chunk in stream:
        print(chunk['message']['content'], end='', flush=True)
    print() # Add a final newline

  
if __name__ == "__main__":
    n1 = randint(1,10)
    n2 = randint(1,10)
    message = f'What is {n1} + {n2}?  '
    response = int(input(message))

    if response == n1 + n2:
        print("Correct")
    else:
        '''
        ai_msg = f"""
            Calculate {message} check the answer against the user\'s respond of {response}.
            Only explain the problem if they got the problem wrong
        """
        '''
        '''
        ai_msg = f"""
            You are a math tutor.

            A student was asked:
            What is {n1} + {n2}?

            The student answered: {response}
            The correct answer is: {n1 + n2}.

            Tell them they got it wrong. 
            Use simple language to explain the correct solution.
            Do not just repeat the answer.
        """
        '''
        ai_msg = f"""
            You are a friendly and encouraging math tutor.

            A student was asked:
            What is {n1} + {n2}?

            The student answered: {response}
            The correct answer is: {n1 + n2}.

            Your task:
            1. Clearly and politely tell the student their answer is incorrect.
            2. NEVER say or imply that the student's answer is correct.
            3. Do not praise, validate, or agree with an incorrect answer.
            4. Explain step by step how to solve the addition problem using simple language.
            5. Help the student understand where they may have made a mistake.
            6. End with an encouraging sentence that motivates them to try again.

            Important:
            - Be supportive, but do not sacrifice correctness to be encouraging.
            - Do not contradict yourself.
            - Do not just repeat the correct answer. Explain how to get it.
            - Make sure every mathematical statement is accurate.
            - The student's answer is WRONG. You must consistently treat it as incorrect
            throughout your entire response.
        """
        stream_from_gemma(models[1],ai_msg)
