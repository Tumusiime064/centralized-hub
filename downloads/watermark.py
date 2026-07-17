from flask import Flask, render_template_string, request, send_file
from PIL import Image, ImageDraw, ImageFont
import os

app = Flask(__name__)
FONT_PATH = "/system/fonts/Roboto-Regular.ttf"

def apply_image_watermark(base_image):
    base = base_image.convert("RGBA")
    layer = Image.new("RGBA", base.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(layer)
    font = ImageFont.truetype(FONT_PATH, 40)
    w, h = base.size
    for x in range(0, w, 300):
        for y in range(0, h, 200):
            draw.text((x, y), "T.MOSES", fill=(255, 255, 255, 50), font=font)
    return Image.alpha_composite(base, layer).convert("RGB")

def apply_video_watermark(input_path, output_path):
    # Uses ffmpeg to overlay watermark
    os.system(f"ffmpeg -i {input_path} -vf \"drawtext=text='T.MOSES':x=(w-tw)/2:y=(h-th)/2:fontsize=100:fontcolor=white@0.3\" -c:v libx264 -preset ultrafast -c:a copy {output_path} -y")

@app.route('/')
def home():
    return render_template_string("""
    <h1>T.Moses Studio</h1>
    <form method="POST" action="/process" enctype="multipart/form-data">
        <input type="file" name="media" required>
        <button type="submit">Process File</button>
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
