import os, json, uuid, base64
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, abort
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from PIL import Image
from io import BytesIO

load_dotenv()
BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "change-this-local-dev-key")
app.config["MAX_CONTENT_LENGTH"] = int(os.getenv("MAX_UPLOAD_MB", "8")) * 1024 * 1024 * 5
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
    "DATABASE_URL", f"sqlite:///{(BASE_DIR / 'instance' / 'reuse_ai.db').as_posix()}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

UPLOAD_DIR = BASE_DIR / "static" / "uploads"
GENERATED_DIR = BASE_DIR / "static" / "generated"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
GENERATED_DIR.mkdir(parents=True, exist_ok=True)
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
MAX_FILES = 5
MAX_FILE_BYTES = 8 * 1024 * 1024

class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(160), nullable=False, default="Untitled reuse project")
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    materials = db.relationship("Material", backref="project", cascade="all, delete-orphan")
    ideas = db.relationship("Idea", backref="project", cascade="all, delete-orphan")

class Material(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("project.id"), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    label = db.Column(db.String(120), nullable=False, default="Unreviewed item")
    category = db.Column(db.String(80), nullable=False, default="unknown")
    confidence = db.Column(db.Float, nullable=True)
    condition_note = db.Column(db.String(500), default="Not assessed")
    confirmed = db.Column(db.Boolean, default=False)

class Idea(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("project.id"), nullable=False)
    name = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, default="")
    difficulty = db.Column(db.String(40), default="Easy")
    cost_min_lkr = db.Column(db.Integer, default=0)
    cost_max_lkr = db.Column(db.Integer, default=0)
    safety = db.Column(db.Text, default="Inspect materials and use adult supervision.")

def allowed_image(path: Path):
    try:
        with Image.open(path) as im:
            im.verify()
            fmt = im.format
        return fmt in ALLOWED_FORMATS
    except Exception:
        return False

def openai_client():
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        return None
    try:
        from openai import OpenAI
        return OpenAI(api_key=key)
    except Exception:
        app.logger.exception("OpenAI client could not be initialized")
        return None

def identify_materials(project, material_rows):
    """Optional vision call. If unavailable, retain user-review placeholders."""
    client = openai_client()
    if not client:
        return
    model = os.getenv("VISION_MODEL", "gpt-4.1-mini")
    for row in material_rows:
        image_path = UPLOAD_DIR / row.filename
        try:
            raw = image_path.read_bytes()
            mime = "image/jpeg"
            with Image.open(image_path) as im:
                mime = Image.MIME.get(im.format, "image/jpeg")
            data_url = f"data:{mime};base64," + base64.b64encode(raw).decode("ascii")
            response = client.responses.create(
                model=model,
                input=[{"role":"user","content":[
                    {"type":"input_text","text":(
                        "Inspect this discarded item photo. Return ONLY JSON with keys "
                        "label, category, confidence, condition_note. Use likely visual material "
                        "only; confidence must be 0 to 1. If uncertain use category unknown and "
                        "low confidence. Never claim chemical composition or safety from a photo. "
                        "Do not recommend handling sharp, mouldy, leaking, chemical or unknown hazardous items."
                    )},
                    {"type":"input_image","image_url":data_url}
                ]}]
            )
            payload = json.loads(response.output_text)
            row.label = str(payload.get("label", "Uncertain item"))[:120]
            row.category = str(payload.get("category", "unknown"))[:80]
            conf = payload.get("confidence")
            row.confidence = float(conf) if isinstance(conf, (int,float)) else None
            row.condition_note = str(payload.get("condition_note", "Needs human inspection"))[:500]
        except Exception as exc:
            app.logger.warning("Vision analysis failed for material %s: %s", row.id, exc)

def generate_ideas(project):
    """Optional LLM ideas; conservative fallback ensures app works without paid APIs."""
    client = openai_client()
    names = [m.label for m in project.materials]
    if client:
        try:
            response = client.responses.create(
                model=os.getenv("IDEA_MODEL", "gpt-4.1-mini"),
                input=(
                    "Create exactly 3 modest, low-risk reuse concepts using these user-reviewed "
                    f"materials: {names}. Return ONLY a JSON array with name, description, difficulty, "
                    "cost_min_lkr, cost_max_lkr, safety. Costs are rough Sri Lankan rupee estimates, "
                    "not quotations. Avoid electrical, structural, food-contact, heat, chemical, "
                    "blade, power-tool or load-bearing projects. Include adult supervision for cutting."
                )
            )
            items = json.loads(response.output_text)
            if isinstance(items, list) and len(items) >= 3:
                for item in items[:3]:
                    project.ideas.append(Idea(
                        name=str(item.get("name","Reuse concept"))[:160],
                        description=str(item.get("description",""))[:3000],
                        difficulty=str(item.get("difficulty","Easy"))[:40],
                        cost_min_lkr=max(0, int(item.get("cost_min_lkr",0))),
                        cost_max_lkr=max(0, int(item.get("cost_max_lkr",0))),
                        safety=str(item.get("safety","Inspect materials; adult supervision required."))[:3000]
                    ))
                return
        except Exception as exc:
            app.logger.warning("Idea generation failed: %s", exc)
    # Clearly labelled fallback ideas, not AI output.
    fallback = [
        ("Desktop organiser", "A lightweight organiser concept using clean, dry cardboard and fabric.", 350, 850),
        ("Decorative planter cover", "A decorative outer sleeve concept; do not use for edible plants or water storage.", 250, 650),
        ("Small storage box", "A small non-load-bearing storage box concept made from clean reusable material.", 400, 950)
    ]
    for name, desc, lo, hi in fallback:
        project.ideas.append(Idea(name=name, description=desc, difficulty="Easy",
            cost_min_lkr=lo, cost_max_lkr=hi,
            safety="Illustrative concept only. Use clean, dry materials. Avoid sharp tools, heating, solvents and load-bearing use."))

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/health")
def health():
    return jsonify({"status":"ok", "database":"configured"})

@app.post("/analyze")
def analyze_upload():
    files = request.files.getlist("images")
    if not files or all(not f.filename for f in files):
        flash("Choose at least one image.", "danger")
        return redirect(url_for("home"))
    if len(files) > MAX_FILES:
        flash(f"Upload no more than {MAX_FILES} images.", "danger")
        return redirect(url_for("home"))
    project = Project(title=(request.form.get("title") or "My reuse project")[:160])
    db.session.add(project)
    db.session.flush()
    saved = []
    try:
        for f in files:
            if not f.filename:
                continue
            data = f.read()
            if len(data) > MAX_FILE_BYTES:
                raise ValueError(f"{f.filename}: file is larger than 8 MB.")
            temp = UPLOAD_DIR / f"{uuid.uuid4().hex}.upload"
            temp.write_bytes(data)
            if not allowed_image(temp):
                temp.unlink(missing_ok=True)
                raise ValueError(f"{f.filename}: use a valid JPG, PNG or WEBP image.")
            with Image.open(temp) as im:
                ext = {"JPEG":".jpg","PNG":".png","WEBP":".webp"}[im.format]
            final_name = f"{uuid.uuid4().hex}{ext}"
            final_path = UPLOAD_DIR / final_name
            temp.replace(final_path)
            saved.append(final_name)
            db.session.add(Material(project_id=project.id, filename=final_name,
                label="Needs review", category="unknown", condition_note="Not yet assessed"))
        db.session.flush()
        identify_materials(project, project.materials)
        db.session.commit()
        return redirect(url_for("review_project", project_id=project.id))
    except Exception as exc:
        db.session.rollback()
        for name in saved:
            (UPLOAD_DIR / name).unlink(missing_ok=True)
        flash(str(exc), "danger")
        return redirect(url_for("home"))

@app.get("/project/<int:project_id>/review")
def review_project(project_id):
    project = Project.query.get_or_404(project_id)
    return render_template("review.html", project=project)

@app.post("/project/<int:project_id>/review")
def save_review(project_id):
    project = Project.query.get_or_404(project_id)
    for material in project.materials:
        material.label = request.form.get(f"label_{material.id}", material.label)[:120]
        material.category = request.form.get(f"category_{material.id}", material.category)[:80]
        material.condition_note = request.form.get(f"condition_{material.id}", material.condition_note)[:500]
        material.confirmed = request.form.get(f"confirmed_{material.id}") == "yes"
    if not all(m.confirmed for m in project.materials):
        flash("Please confirm each material after checking it in person.", "warning")
        db.session.commit()
        return redirect(url_for("review_project", project_id=project.id))
    project.ideas.clear()
    db.session.flush()
    generate_ideas(project)
    db.session.commit()
    return redirect(url_for("project_detail", project_id=project.id))

@app.get("/project/<int:project_id>")
def project_detail(project_id):
    project = Project.query.get_or_404(project_id)
    return render_template("project.html", project=project)

@app.get("/history")
def history():
    projects = Project.query.order_by(Project.created_at.desc()).all()
    return render_template("history.html", projects=projects)

@app.get("/studio/<int:idea_id>")
def studio(idea_id):
    idea = Idea.query.get_or_404(idea_id)
    return render_template("studio.html", idea=idea)

@app.get("/demo")
def demo():
    return render_template("demo.html")

@app.errorhandler(413)
def too_large(_):
    flash("Upload too large. Keep each image under 8 MB and upload up to 5 images.", "danger")
    return redirect(url_for("home"))

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1")
