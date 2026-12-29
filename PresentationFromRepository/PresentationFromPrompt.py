import os
os.environ["NO_PROXY"] = "localhost,127.0.0.1"

import ollama
from pydantic import BaseModel, Field
from typing import List
from pptx import Presentation

from ollama import Client

client = Client(
    host="http://127.0.0.1:11434",
    trust_env=False
)

# 1. Define the strict output schema
class SlideContent(BaseModel):
    title: str = Field(description="Short, punchy slide header")
    bullets: List[str] = Field(description="3 to 4 concise bullet points, max 12 words each")
    speaker_notes: str = Field(description="Detailed talking points for the presenter")

class PresentationDeck(BaseModel):
    main_title: str = Field(description="Main presentation title")
    subtitle: str = Field(description="Subtitle")
    slides: List[SlideContent] = Field(description="List of 3 to 5 content slides")

# 2. Define the deterministic PowerPoint builder
def build_pptx(deck: PresentationDeck, filename: str = "ollama_deck.pptx") -> str:
    prs = Presentation()

    # Title Slide
    title_slide = prs.slides.add_slide(prs.slide_layouts[0])
    title_slide.shapes.title.text = deck.main_title
    title_slide.placeholders[1].text = deck.subtitle

    # Content Slides
    for slide_data in deck.slides:
        slide = prs.slides.add_slide(prs.slide_layouts[1])
        slide.shapes.title.text = slide_data.title

        # Add bullet points
        tf = slide.placeholders[1].text_frame
        for i, bullet in enumerate(slide_data.bullets):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = bullet
            p.level = 0

        # Add speaker notes
        notes_slide = slide.notes_slide
        notes_slide.notes_text_frame.text = slide_data.speaker_notes

    prs.save(filename)
    return filename

# 3. Run the Ollama Agent step
def generate_presentation(topic: str, model: str = "llama3.2:3b"):
    print(f"Generating slide content using {model}...")
    
    response = client.chat(
        model=model,
        messages=[
            {
                "role": "system",
                "content": "You are an expert presentation designer. Create clear, concise slides."
            },
            {
                "role": "user",
                "content": f"Create a presentation about: {topic}"
            }
        ],
        # Enforce the Pydantic schema on Ollama's output
        format=PresentationDeck.model_json_schema(),
        options={"temperature": 0.2} # Low temperature keeps JSON structure reliable
    )

    # Validate the JSON string back into a Python object
    deck_data = PresentationDeck.model_validate_json(response.message.content)
    
    # Build the file
    output_file = build_pptx(deck_data)
    print(f"Done! Saved presentation to {output_file}")

if __name__ == "__main__":
    prompt = input("Enter the guiding statement for the presentation")
    generate_presentation(prompt)
