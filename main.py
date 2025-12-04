from flask import Flask, request, jsonify
from moviepy.editor import *
import requests
import os
import uuid

app = Flask(__name__)

MEDIA_FOLDER = "media"
os.makedirs(MEDIA_FOLDER, exist_ok=True)

def download_file(url, filename):
    response = requests.get(url)
    if response.status_code == 200:
        with open(filename, "wb") as f:
            f.write(response.content)
    return filename

def create_video(data):
    video_id = str(uuid.uuid4())
    video_path = os.path.join(MEDIA_FOLDER, f"{video_id}.mp4")

    # Téléchargement des images
    image_clips = []
    for i, url in enumerate(data["images"]):
        img_path = os.path.join(MEDIA_FOLDER, f"{video_id}_img_{i}.jpg")
        download_file(url, img_path)
        img_clip = ImageClip(img_path).set_duration(2.5).resize(height=1920).set_position("center")
        image_clips.append(img_clip)

    # Vidéo finale
    slideshow = concatenate_videoclips(image_clips, method="compose")

    # Voix
    voice_path = os.path.join(MEDIA_FOLDER, f"{video_id}_voice.mp3")
    download_file(data["voice"], voice_path)
    voice = AudioFileClip(voice_path)

    # Musique
    music_path = os.path.join(MEDIA_FOLDER, f"{video_id}_music.mp3")
    download_file(data["music"], music_path)
    music = AudioFileClip(music_path).volumex(0.2)

    # Durée de la vidéo = voix
    slideshow = slideshow.set_audio(CompositeAudioClip([music, voice.set_start(0)]))
    final_clip = slideshow.set_duration(voice.duration)

    # Export
    final_clip.write_videofile(video_path, fps=24, codec="libx264", audio_codec="aac")

    return video_path

@app.route("/assemble", methods=["POST"])
def assemble():
    data = request.json
    if not data:
        return jsonify({"error": "Missing data"}), 400

    try:
        video_path = create_video(data)
        return jsonify({
            "status": "success",
            "video_path": video_path
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
