import gradio as gr
from shield import protect

def run(img, strength, steps, progress=gr.Progress()):
    if img is None:
        raise gr.Error("Upload a photo first.")
    return protect(img, strength, int(steps), progress)

gr.Interface(
    run,
    [gr.Image(type="pil", label="Your photo"),
     gr.Slider(2, 16, 8, step=1, label="Strength (higher is more visible)"),
     gr.Slider(50, 500, 200, step=50, label="Steps")],
    gr.Image(type="pil", format="png", label="Protected"),
    title="PixelShield",
    description="Makes AI editing of your photos harder. It is not a guarantee.",
).launch()
