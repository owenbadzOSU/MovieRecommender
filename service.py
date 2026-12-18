import zmq
import pyttsx3
import os
import json

def create_engine(voice_type):

    # initalize the TTS engine
    
    engine = pyttsx3.init()
    voices = engine.getProperty("voices")

    # Switches from male to female depending on what was in the request
    if voice_type == "female":
        engine.setProperty("voice", voices[1].id)
    else:
        engine.setProperty("voice", voices[0].id)

    return engine


def ensure_audio_directory():
    

    if not os.path.exists("audio"):
        os.makedirs("audio")


def generate_audio(text, voice_type):
    # generate the audio file
    
    ensure_audio_directory()

    file_path = "./audio/output.wav"

    engine = create_engine(voice_type)

    engine.save_to_file(text, file_path)
    engine.runAndWait()

    engine.stop()
    del engine

    return file_path


def process_request(message):
    # processes the incoming request and returns a response.

    text_to_speak = message.get("text", "")
    voice_type = message.get("voice", "female")

    print(f"Received request: {text_to_speak}")

    if not text_to_speak:
        return {"status": "error", "message": "No text provided"}

    file_path = generate_audio(text_to_speak, voice_type)

    return {"status": "success", "file_path": file_path}


def start_server():
    
    # set up ZeroMQ
    context = zmq.Context()
    socket = context.socket(zmq.REP)
    socket.bind("tcp://*:5556")

    print("TTS service is running on port 5556...")

    while True:
        message = socket.recv_json()

        response = process_request(message)

        socket.send_json(response)


if __name__ == "__main__":
    start_server()