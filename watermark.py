from flask import Flask, render_template_string, request, send_file
from PIL import Image, ImageDraw, ImageFont
import os

app = Flask(__name__)
# Android system font path
FONT_PATH = "/system/fonts/DroidSans-Bold.ttf"

def apply_image_watermark(base_image):
    base = base_image.convert("RGBA")
    txt = Image.new("RGBA", base.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(txt)
    try: font = ImageFont.truetype(FONT_PATH, 100)
    except: font = ImageFont.load_default()
    w, h = base.size
    draw.text((w-400, h-150), "T.MOSES", fill=(255, 255, 255, 200), font=font)
    return Image.alpha_composite(base, txt).convert("RGB")

def apply_video_watermark(input_path, output_path):
    cmd = f"ffmpeg -i {input_path} -vf \"drawtext=text='T.MOSES':x=w-tw-50:y=h-th-50:fontsize=100:fontcolor=white@0.8\" -c:a copy {output_path} -y"
    os.system(cmd)

@app.route('/')
def home():
    return render_template_string("""
    <h1>T.Moses Studio</h1>
    <form method="POST" action="/process" enctype="multipart/form-data">
        <input type="file" name="media" accept="image/*,video/*" required><br><br>
        <button type="submit">PROCESS MEDIA</button>
    </form>
    """)

@app.route('/process', methods=['POST'])
def process():
    file = request.files['media']
    if file.filename.lower().endswith(('.mp4', '.mov')):
        file.save("in.mp4")
        apply_video_watermark("in.mp4", "out.mp4")
        return send_file("out.mp4")
    else:
        img = Image.open(file.stream)
        res = apply_image_watermark(img)
        res.save("out.jpg", "JPEG")
        return send_file("out.jpg")

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
