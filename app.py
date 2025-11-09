import gradio as gr
from sidekick import Sidekick
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv(override=True)

if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError("GOOGLE_API_KEY not found in environment variables")

async def setup():
    print("Initializing Sidekick...")
    sidekick = Sidekick()
    await sidekick.setup()
    print("Sidekick initialized successfully!")
    return sidekick

async def process_message(sidekick, message, history):
    if sidekick is None:
        print("Error: Sidekick not initialized!")
        return history + [{"role": "assistant", "content": "Error: Please refresh the page. Sidekick failed to initialize."}], sidekick
    
    results = await sidekick.run_superstep(message, history)
    return results, sidekick


async def reset():
    new_sidekick = Sidekick()
    await new_sidekick.setup()
    return "", None, new_sidekick


def free_resources(sidekick):
    print("Cleaning up")
    try:
        if sidekick:
            sidekick.cleanup()
    except Exception as e:
        print(f"Exception during cleanup: {e}")


with gr.Blocks(title="Sidekick", theme=gr.themes.Default(primary_hue="emerald")) as ui:
    gr.Markdown("## Sidekick AI Assistant")
    sidekick = gr.State(None, delete_callback=free_resources)

    with gr.Row():
        chatbot = gr.Chatbot(label="Sidekick", height=400, type="messages")
    with gr.Row():
        message = gr.Textbox(
            show_label=False, 
            placeholder="Ask me anything or request a task (e.g., 'Run Python code to calculate fibonacci', 'Search for AI news', 'Browse to github.com')",
            scale=9
        )
        go_button = gr.Button("Send", variant="primary", scale=1)
    with gr.Row():
        reset_button = gr.Button("Reset", variant="stop")

    # Initialize sidekick on load
    ui.load(setup, None, [sidekick])
    
    # Process message then clear textbox
    submit_event = message.submit(
        process_message, [sidekick, message, chatbot], [chatbot, sidekick],
        show_progress="minimal"
    )
    submit_event.then(lambda: "", None, [message])
    
    click_event = go_button.click(
        process_message, [sidekick, message, chatbot], [chatbot, sidekick],
        show_progress="minimal"
    )
    click_event.then(lambda: "", None, [message])
    
    reset_button.click(reset, None, [message, chatbot, sidekick])


if __name__ == "__main__":
    ui.launch(inbrowser=True)
