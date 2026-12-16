from pathlib import Path
from uuid import uuid4
from flask import Flask, render_template, request, jsonify, url_for
from PIL import Image, ImageDraw, ImageFont, ImageOps
import qrcode
import io

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "static" / "uploads"
OUTPUT_DIR = BASE_DIR / "static" / "generated"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024  # 8 MB
ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}

def load_font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            pass
    return ImageFont.load_default()

def fit_text(draw, text, max_width, start_size, bold=False):
    size = start_size
    while size > 15:
        font = load_font(size, bold)
        if draw.textbbox((0, 0), text, font=font)[2] <= max_width:
            return font
        size -= 1
    return load_font(size, bold)

def make_id_card(name, admission, student_class, academic_year, photo_path, output_path):
    W, H = 1200, 760
    navy = (8, 39, 116)
    blue = (8, 77, 190)
    yellow = (255, 207, 0)
    white = (255, 255, 255)
    ink = (10, 25, 65)

    card = Image.new("RGB", (W, H), white)
    draw = ImageDraw.Draw(card)

    # Rounded card frame and school header
    draw.rounded_rectangle((8, 8, W-8, H-8), radius=34, fill=white, outline=navy, width=8)
    draw.rounded_rectangle((12, 12, W-12, 205), radius=30, fill=navy)
    draw.rectangle((12, 160, W-12, 205), fill=navy)
    draw.polygon([(12, 180), (W-12, 180), (W-12, 226), (600, 260), (12, 226)], fill=yellow)
    draw.polygon([(12, 190), (W-12, 190), (W-12, 222), (600, 250), (12, 222)], fill=blue)

    # Simple school crest
    draw.ellipse((65, 48, 175, 158), outline=yellow, width=8)
    draw.text((91, 73), "✦", font=load_font(56, True), fill=yellow)
    draw.text((205, 65), "BRIGHT FUTURE", font=load_font(58, True), fill=white)
    draw.text((207, 128), "PUBLIC SCHOOL", font=load_font(42, True), fill=white)

    # Student photo
    photo_box = (65, 275, 445, 625)
    draw.rounded_rectangle(photo_box, radius=22, fill=(225, 235, 250), outline=blue, width=5)
    try:
        photo = Image.open(photo_path).convert("RGB")
        photo = ImageOps.fit(photo, (360, 340), method=Image.Resampling.LANCZOS, centering=(0.5, 0.35))
        mask = Image.new("L", photo.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, 359, 339), radius=16, fill=255)
        card.paste(photo, (75, 280), mask)
    except Exception:
        draw.text((135, 425), "STUDENT PHOTO", font=load_font(28, True), fill=navy)

    # Student details
    x = 500
    draw.text((x, 300), name, font=fit_text(draw, name, 630, 58, True), fill=navy)
    draw.rounded_rectangle((x, 385, 1090, 455), radius=18, fill=yellow)
    draw.text((x+22, 399), admission, font=fit_text(draw, admission, 540, 39, True), fill=ink)
    draw.text((x, 490), "CLASS:", font=load_font(32, True), fill=ink)
    draw.text((x+165, 490), student_class, font=fit_text(draw, student_class, 400, 34, True), fill=ink)
    draw.text((x, 555), "ACADEMIC YEAR:", font=load_font(28, True), fill=ink)
    draw.text((x, 600), academic_year, font=load_font(34, True), fill=ink)

    # QR code
    qr_data = f"Bright Future Public School|{name}|{admission}|{student_class}|{academic_year}"
    qr = qrcode.QRCode(box_size=5, border=2)
    qr.add_data(qr_data)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white").convert("RGB").resize((150, 150))
    card.paste(qr_img, (70, 630))

    # Principal signature area
    draw.line((875, 675, 1090, 675), fill=ink, width=2)
    draw.text((925, 685), "PRINCIPAL", font=load_font(22, True), fill=ink)

    # Yellow lower accent
    draw.arc((10, 650, 1190, 850), start=190, end=350, fill=yellow, width=13)
    card.save(output_path, quality=95)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/generate", methods=["POST"])
def generate():
    name = request.form.get("name", "").strip()
    admission = request.form.get("admission", "").strip()
    student_class = request.form.get("student_class", "").strip()
    academic_year = request.form.get("academic_year", "2025 - 2026").strip()
    photo = request.files.get("photo")

    if not all([name, admission, student_class, photo]):
        return jsonify(error="Please complete all fields and upload a student photo."), 400
    extension = Path(photo.filename).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        return jsonify(error="Please upload a PNG, JPG, JPEG or WEBP image."), 400

    token = uuid4().hex
    photo_path = UPLOAD_DIR / f"{token}{extension}"
    output_path = OUTPUT_DIR / f"{token}.png"
    photo.save(photo_path)

    try:
        make_id_card(name, admission, student_class, academic_year, photo_path, output_path)
    except Exception as exc:
        photo_path.unlink(missing_ok=True)
        return jsonify(error=f"Could not generate the ID card: {exc}"), 500

    return jsonify(
        message="ID card generated successfully!",
        image=url_for("static", filename=f"generated/{token}.png")
    )

if __name__ == "__main__":
    app.run(debug=True)