from nicegui import ui, app
import httpx
from tempfile import NamedTemporaryFile
from dotenv import load_dotenv
import os

# ----- Load Environment Variables -----
load_dotenv(dotenv_path="frontend.env")
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8080")
FRONTEND_HOST = os.getenv("FRONTEND_HOST", "0.0.0.0")
FRONTEND_PORT = int(os.getenv("FRONTEND_PORT", 3000))

# ----- JavaScript Snippets -----
def get_voice_recording_js():
    return f'''
    console.log('[JS] Requesting microphone access...');
    window.recorderChunks = [];
    navigator.mediaDevices.getUserMedia({{ audio: true }})
      .then(stream => {{
        console.log('[JS] Microphone access granted. Starting recorder.');
        window.mediaRecorder = new MediaRecorder(stream);
        mediaRecorder.ondataavailable = e => {{
          recorderChunks.push(e.data);
        }};
        mediaRecorder.onstop = () => {{
          const blob = new Blob(recorderChunks, {{ type: 'audio/wav' }});
          const formData = new FormData();
          formData.append('file', blob, 'voice.wav');
          fetch('{BACKEND_URL}/_nicegui/upload_voice', {{
            method: 'POST',
            body: formData
          }}).then(response => {{
            if (!response.ok) {{
              alert('Upload failed: ' + response.status);
            }} else {{
              alert('Upload success');
            }}
          }}).catch(error => {{
            alert('Upload error: ' + error.message);
          }});
        }};
        mediaRecorder.start();
      }}).catch(error => {{
        alert('Microphone access denied: ' + error.message);
      }});
    '''

# ----- NiceGUI Frontend -----
ui.label("Event Submission Form")
debug_toggle = ui.toggle({True: 'Debug ON', False: 'Debug OFF'}, value=True)

with ui.row():
    with ui.column():
        actor_input = ui.input("Actor", value="Racer")  # Input for actor with default value
        context_input = ui.input("Context", value="default")  # Input for context with default value
        user_input_text = ui.input("Text input (for testing voice)")
        submit_button = ui.button("Submit Event")
        record_button = ui.button("Start Voice Recording")
        is_recording = {'active': False}

        def toggle_recording():
            if not is_recording['active']:
                record_button.text = "STOP"
                is_recording['active'] = True
                ui.run_javascript(get_voice_recording_js())
            else:
                record_button.text = "Start Voice Recording"
                is_recording['active'] = False
                ui.run_javascript('mediaRecorder.stop();')

        record_button.on("click", toggle_recording)
        response_audio = ui.audio(src='')

    with ui.column():
        def create_game_event_button(label: str, action_name: str):
            async def on_click():
                if debug_toggle.value:  # Check if debug is enabled
                    ui.run_javascript(f"console.log('[DEBUG] Game event triggered: {action_name}');")  # Browser console
                    print(f"[DEBUG] Game event triggered: {action_name}")  # Python console
                    print(f"[DEBUG] Sending data: {{'action': '{action_name}', 'actor': '{actor_input.value}', 'context': '{context_input.value}'}}")
                data = {"action": action_name, "actor": actor_input.value, "context": context_input.value}
                async with httpx.AsyncClient() as client:
                    r = await client.post(f"{BACKEND_URL}/event", json={"type": "gameEvent", "data": data})
                    if debug_toggle.value:  # Log response details if debug is enabled
                        print(f"[DEBUG] Response status: {r.status_code}")
                        print(f"[DEBUG] Response content: {r.content}")
                    if r.status_code == 200:
                        temp_audio = NamedTemporaryFile(delete=False, suffix=".wav")
                        temp_audio.write(r.content)
                        temp_audio.flush()
                        response_audio.src = temp_audio.name
                        response_audio.autoplay = True
                        response_audio.update()
                    else:
                        ui.notify("Error processing game event")
            ui.button(label).on("click", on_click)

        for i in range(1, 6):
            create_game_event_button(f"Game Event {i}", f"gameEvent{i}")

async def send_event():
    if debug_toggle.value:  # Check if debug is enabled
        ui.run_javascript(f"console.log('[DEBUG] User input event triggered: {user_input_text.value}');")  # Browser console
        print(f"[DEBUG] User input event triggered: {user_input_text.value}")  # Python console
        print(f"[DEBUG] Sending data: {{'text': '{user_input_text.value}', 'actor': '{actor_input.value}', 'context': '{context_input.value}'}}")
    data = {
        "text": user_input_text.value,
        "actor": actor_input.value,
        "context": context_input.value,
        "action":"userInput"
    }
    async with httpx.AsyncClient() as client:
        r = await client.post(f"{BACKEND_URL}/event", json={"type": "userInput", "data": data})
        if debug_toggle.value:  # Log response details if debug is enabled
            print(f"[DEBUG] Response status: {r.status_code}")
            print(f"[DEBUG] Response content: {r.content}")
        if r.status_code == 200:
            temp_audio = NamedTemporaryFile(delete=False, suffix=".wav")
            temp_audio.write(r.content)
            temp_audio.flush()
            response_audio.src = temp_audio.name
            response_audio.autoplay = True
            response_audio.update()
        else:
            ui.notify("Error processing event")

submit_button.on("click", send_event)

if __name__ in {"__main__", "__mp_main__"}:
    ui.run(host=FRONTEND_HOST, port=FRONTEND_PORT)
