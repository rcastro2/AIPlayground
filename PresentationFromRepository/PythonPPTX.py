from pptx import Presentation

# 1. Initialize a new presentation object
prs = Presentation()

# 2. Add a Title Slide (Layout 0 is the standard Title Slide)
title_slide_layout = prs.slide_layouts[0]
slide1 = prs.slides.add_slide(title_slide_layout)

# Set the title and subtitle
slide1.shapes.title.text = "Hello, Python!"
slide1.placeholders[1].text = "Automated presentations made simple"

# 3. Add a Content Slide (Layout 1 is Title and Content)
bullet_slide_layout = prs.slide_layouts[1]
slide2 = prs.slides.add_slide(bullet_slide_layout)

# Set the slide title
slide2.shapes.title.text = "Key Takeaways"

# Access the body placeholder and add bullet points
body_shape = slide2.placeholders[1]
tf = body_shape.text_frame
tf.text = "First bullet point"  # Sets the initial paragraph

# Add additional bullet points
p = tf.add_paragraph()
p.text = "Second bullet point"
p.level = 0  # Main bullet level

p2 = tf.add_paragraph()
p2.text = "Sub-bullet point"
p2.level = 1  # Indented sub-bullet

# 4. Save the presentation
prs.save("my_presentation.pptx")
print("Presentation saved successfully!")
