import os
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.label import Label
from kivy.uix.filechooser import FileChooserIconView
from kivy.core.window import Window
from PIL import Image, ImageDraw, ImageFont

# Set a mobile-friendly window size for testing
Window.clearcolor = (0.07, 0.07, 0.07, 1)

class WatermarkMobileApp(App):
    def build(self):
        self.title = "T.Moses Studio Mobile"
        layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        # App Header
        layout.add_widget(Label(text="T.Moses Watermark Studio", font_size='24sp', bold=True, color=(0, 0.67, 0.71, 1)))
        layout.add_widget(Label(text="Select a photo or video to apply a transparent centered watermark.", font_size='14sp', color=(0.7, 0.7, 0.7, 1)))
        
        # Custom Text Input
        self.text_input = TextInput(text="T.Moses", multiline=False, size_hint_y=None, height=50, background_color=(0.2, 0.2, 0.2, 1), foreground_color=(1, 1, 1, 1))
        layout.add_widget(self.text_input)
        
        # Native Mobile File Chooser
        self.file_chooser = FileChooserIconView(path="/sdcard/Download", size_hint_y=0.6)
        layout.add_widget(self.file_chooser)
        
        # Process Button
        process_btn = Button(text="⚡ Process & Center Media", size_hint_y=None, height=60, background_color=(0, 0.67, 0.71, 1), font_size='18sp', bold=True)
        process_btn.bind(on_press=self.process_media)
        layout.add_widget(process_btn)
        
        # Status Label
        self.status_label = Label(text="Ready", font_size='14sp', color=(0.5, 0.5, 0.5, 1))
        layout.add_widget(self.status_label)
        
        return layout

    def process_media(self, instance):
        selected = self.file_chooser.selection
        if not selected:
            self.status_label.text = "❌ Error: Please select a file first!"
            return
            
        file_path = selected[0]
        watermark_text = self.text_input.text
        self.status_label.text = "⏳ Processing... please wait."
        
        filename = file_path.lower()
        try:
            if filename.endswith(('.mp4', '.mov', '.avi', '.mkv')):
                output = self.watermark_video(file_path, watermark_text)
            else:
                output = self.watermark_photo(file_path, watermark_text)
            self.status_label.text = f"✅ Saved cleanly to:\n{output}"
        except Exception as e:
            self.status_label.text = f"❌ Error: {str(e)}"

    def watermark_photo(self, path, text):
        base = Image.open(path).convert("RGBA")
        layer = Image.new("RGBA", base.size, (255, 255, 255, 0))
        draw = ImageDraw.Draw(layer)
        
        font_size = int(base.size[0] * 0.08)
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except IOError:
            font = ImageFont.load_default()
            
        bbox = draw.textbbox((0, 0), text, font=font)
        x = (base.size[0] - (bbox[2] - bbox[0])) // 2
        y = (base.size[1] - (bbox[3] - bbox[1])) // 2
        
        # TRANSPARENCY: Alpha channel set to 90 (out of 255) makes it beautifully see-through
        draw.text((x, y), text, fill=(255, 255, 255, 90), font=font)
        
        final = Image.alpha_composite(base, layer).convert("RGB")
        out_path = "/sdcard/Download/WM_Centered_Photo.jpg"
        final.save(out_path, "JPEG")
        return out_path

    def watermark_video(self, path, text):
        out_path = "/sdcard/Download/WM_Centered_Video.mp4"
        if os.path.exists(out_path):
            os.remove(out_path)
        
        # TRANSPARENCY: "white@0.3" sets video text overlay opacity to a sleek 30% transparency
        cmd = f'ffmpeg -i "{path}" -vf "drawtext=text=\'{text}\':x=(w-tw)/2:y=(h-th)/2:fontsize=54:fontcolor=white@0.3" -c:a copy "{out_path}" -y'
        os.system(cmd)
        return out_path

if __name__ == '__main__':
    WatermarkMobileApp().run()
