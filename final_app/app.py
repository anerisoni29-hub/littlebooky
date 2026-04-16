
import os
import json
import sqlite3
import uuid
from datetime import datetime
from functools import wraps

from flask import (
    Flask, render_template, request, redirect, url_for, flash,
    session, send_from_directory, abort
)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

from gemini_helper import generate_story_package
from ai_illustration import apply_child_cartoon_to_story
from nvidia_image_helper import apply_nvidia_images_to_story

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "instance", "site.db")
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
GENERATED_FOLDER = os.path.join(BASE_DIR, "static", "generated")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-me-in-env")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

THEME_CATALOG = [
    {"value": "Space Adventure", "slug": "space", "title": "Space Adventure", "tagline": "A cinematic journey through constellations, brave choices, and glowing galaxies.", "accent": "Midnight cosmos"},
    {"value": "Jungle Quest", "slug": "jungle", "title": "Jungle Quest", "tagline": "A lush expedition filled with friendship, discovery, and vibrant wildlife.", "accent": "Emerald explorer"},
    {"value": "Ocean Discovery", "slug": "ocean", "title": "Ocean Discovery", "tagline": "A premium underwater tale with coral kingdoms, mystery, and courage.", "accent": "Deep sea dream"},
    {"value": "Princess Fairytale", "slug": "castle", "title": "Princess Fairytale", "tagline": "A graceful palace adventure shaped by confidence, wonder, and heart.", "accent": "Royal elegance"},
    {"value": "Bedtime Magic", "slug": "bedtime", "title": "Bedtime Magic", "tagline": "A soft moonlit bedtime story wrapped in warmth and imagination.", "accent": "Moonlight comfort"},
    {"value": "Superhero Dream", "slug": "hero", "title": "Superhero Dream", "tagline": "A bold modern adventure about kindness, strength, and saving the day.", "accent": "Hero energy"},
]


os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(GENERATED_FOLDER, exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, "instance"), exist_ok=True)


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            child_name TEXT NOT NULL,
            parent_name TEXT NOT NULL,
            relationship TEXT NOT NULL,
            theme TEXT NOT NULL,
            dedication TEXT,
            photo_filenames TEXT,
            story_json TEXT NOT NULL,
            cover_title TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            customer_name TEXT NOT NULL,
            customer_email TEXT NOT NULL,
            status TEXT NOT NULL,
            total_amount REAL NOT NULL,
            created_at TEXT NOT NULL,
            tracking_code TEXT NOT NULL,
            FOREIGN KEY(book_id) REFERENCES books(id),
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)
    conn.commit()
    conn.close()


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def login_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in first.", "warning")
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)
    return wrapped




def _clean_story_title(value):
    value = re.sub(r"^\s*(?:page\s*\d+\s*[:\-–—]\s*|title\s*[:\-–—]\s*)", "", (value or ""), flags=re.I)
    value = re.sub(r"\s+", " ", value).strip(" .:-\n\t")
    return value or "Story Page"


def _clean_story_text(value):
    text = (value or "").replace("\r", "\n")
    text = re.sub(r"^\s*(?:page\s*\d+\s*[:\-–—]\s*|story\s*[:\-–—]\s*|text\s*[:\-–—]\s*)", "", text, flags=re.I)
    lines = []
    for raw_line in text.split("\n"):
        line = raw_line.strip()
        if not line:
            continue
        if re.match(r"^(?:illustration\s*prompt|image\s*prompt|scene\s*prompt|prompt|visual\s*prompt)\s*[:\-–—]", line, flags=re.I):
            continue
        lines.append(line)
    text = " ".join(lines)
    text = re.sub(r"\b(?:this|the)\s+(?:illustration|image|page)\s+shows\b[^.?!]*[.?!]?", "", text, flags=re.I)
    text = re.sub(r"\bon\s+this\s+page\b[^.?!]*[.?!]?", "", text, flags=re.I)
    text = re.sub(r"\bin\s+this\s+page\b[^.?!]*[.?!]?", "", text, flags=re.I)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def parse_story_json(book_row):
    try:
        story = json.loads(book_row["story_json"]) if book_row and book_row["story_json"] else {}
    except Exception:
        return {}

    if not isinstance(story, dict):
        return {}

    cleaned_pages = []
    for idx, page in enumerate(story.get("pages", []), start=1):
        if not isinstance(page, dict):
            continue
        cleaned_page = dict(page)
        cleaned_page["page_number"] = page.get("page_number") or idx
        cleaned_page["title"] = _clean_story_title(page.get("title") or f"Page {idx}")
        cleaned_page["text"] = _clean_story_text(page.get("text") or "")
        cleaned_pages.append(cleaned_page)

    story["pages"] = cleaned_pages
    cover_fallback = book_row["cover_title"] if book_row and "cover_title" in book_row.keys() else "My Storybook"
    story["cover_title"] = _clean_story_title(story.get("cover_title") or cover_fallback)
    return story


def get_book_page_count(book_row):
    story = parse_story_json(book_row)
    try:
        return int(story.get("page_count") or len(story.get("pages", [])) or 10)
    except Exception:
        return 10


def calculate_book_price(page_count):
    page_count = max(6, min(20, int(page_count or 10)))
    base_price = 499
    extra_page_price = 35
    return base_price + max(0, page_count - 6) * extra_page_price


def build_checkout_summary(book_row):
    page_count = get_book_page_count(book_row)
    book_price = calculate_book_price(page_count)
    return {
        "page_count": page_count,
        "book_price": book_price,
        "delivery_price": 0,
        "total_price": book_price,
        "price_note": f"₹499 for 6 pages + ₹35 for each extra page. Selected: {page_count} pages.",
    }

def current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return user


@app.context_processor
def inject_user():
    return {"current_user": current_user(), "theme_catalog": THEME_CATALOG}


@app.route("/")
def index():
    return render_template("index.html", theme_catalog=THEME_CATALOG)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not full_name or not email or not password:
            flash("Please fill all fields.", "danger")
            return render_template("register.html")

        conn = get_db()
        existing = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing:
            conn.close()
            flash("Email already registered. Please log in.", "warning")
            return redirect(url_for("login"))

        conn.execute(
            "INSERT INTO users (full_name, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
            (full_name, email, generate_password_hash(password), datetime.utcnow().isoformat())
        )
        conn.commit()
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        conn.close()

        session["user_id"] = user["id"]
        flash("Account created successfully.", "success")
        return redirect(url_for("dashboard"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        conn.close()

        if not user or not check_password_hash(user["password_hash"], password):
            flash("Invalid email or password.", "danger")
            return render_template("login.html")

        session["user_id"] = user["id"]
        flash("Welcome back.", "success")
        return redirect(url_for("dashboard"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.", "info")
    return redirect(url_for("index"))


@app.route("/create", methods=["GET", "POST"])
@login_required
def create_story():
    if request.method == "POST":
        child_name = request.form.get("child_name", "").strip()
        parent_name = request.form.get("parent_name", "").strip()
        relationship = request.form.get("relationship", "").strip()
        theme = request.form.get("theme", "").strip()
        dedication = request.form.get("dedication", "").strip()
        page_count = request.form.get("page_count", "10").strip()

        if not all([child_name, parent_name, relationship, theme]):
            flash("Please complete all required fields.", "danger")
            return render_template("create_story.html", theme_catalog=THEME_CATALOG)

        uploaded_files = request.files.getlist("photos")
        saved_photos = []

        for file in uploaded_files:
            if file and file.filename and allowed_file(file.filename):
                unique_name = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
                file_path = os.path.join(UPLOAD_FOLDER, unique_name)
                file.save(file_path)
                saved_photos.append(unique_name)

        try:
            story_package = generate_story_package(
                child_name=child_name,
                parent_name=parent_name,
                relationship=relationship,
                theme=theme,
                dedication=dedication,
                page_count=page_count
            )

            if saved_photos:
                primary_photo_path = os.path.join(UPLOAD_FOLDER, saved_photos[0])
                story_package, art_provider = apply_nvidia_images_to_story(
                    story_package=story_package,
                    child_name=child_name,
                    theme=theme,
                )
                if art_provider != "nvidia":
                    story_package, art_provider = apply_child_cartoon_to_story(
                        story_package=story_package,
                        source_photo_path=primary_photo_path,
                        child_name=child_name,
                        theme=theme,
                    )
                flash(f"Story images prepared using {art_provider} mode.", "info")
        except Exception as exc:
            flash(f"Story generation failed: {exc}", "danger")
            return render_template("create_story.html", theme_catalog=THEME_CATALOG)

        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO books (
                user_id, child_name, parent_name, relationship, theme, dedication,
                photo_filenames, story_json, cover_title, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            session["user_id"],
            child_name,
            parent_name,
            relationship,
            theme,
            dedication,
            json.dumps(saved_photos),
            json.dumps(story_package),
            story_package["cover_title"],
            datetime.utcnow().isoformat()
        ))
        conn.commit()
        book_id = cur.lastrowid
        conn.close()

        flash("Your storybook was created successfully.", "success")
        return redirect(url_for("book_detail", book_id=book_id))

    return render_template("create_story.html", theme_catalog=THEME_CATALOG)


@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_db()
    books = conn.execute("""
        SELECT * FROM books
        WHERE user_id = ?
        ORDER BY id DESC
    """, (session["user_id"],)).fetchall()

    orders = conn.execute("""
        SELECT orders.*, books.cover_title
        FROM orders
        JOIN books ON books.id = orders.book_id
        WHERE orders.user_id = ?
        ORDER BY orders.id DESC
    """, (session["user_id"],)).fetchall()
    conn.close()

    prepared_books = []
    for book in books:
        story = parse_story_json(book)
        pages = story.get("pages", [])
        prepared_books.append({
            "id": book["id"],
            "theme": book["theme"],
            "child_name": book["child_name"],
            "cover_title": story.get("cover_title") or book["cover_title"],
            "page_count": int(story.get("page_count") or len(pages) or 0),
            "cover_image": (pages[0].get("image_path") if pages else None),
            "created_at": book["created_at"],
        })

    dashboard_stats = {
        "book_count": len(prepared_books),
        "order_count": len(orders),
        "page_total": sum(book["page_count"] for book in prepared_books),
    }

    return render_template("dashboard.html", books=prepared_books, orders=orders, dashboard_stats=dashboard_stats)


@app.route("/book/<int:book_id>")
@login_required
def book_detail(book_id):
    conn = get_db()
    book = conn.execute("""
        SELECT * FROM books
        WHERE id = ? AND user_id = ?
    """, (book_id, session["user_id"])).fetchone()
    conn.close()

    if not book:
        abort(404)

    story = parse_story_json(book)
    photos = json.loads(book["photo_filenames"] or "[]")
    checkout_summary = build_checkout_summary(book)
    return render_template("book_detail.html", book=book, story=story, photos=photos, checkout_summary=checkout_summary)


@app.route("/checkout/<int:book_id>", methods=["GET", "POST"])
@login_required
def checkout(book_id):
    conn = get_db()
    book = conn.execute("""
        SELECT * FROM books
        WHERE id = ? AND user_id = ?
    """, (book_id, session["user_id"])).fetchone()

    if not book:
        conn.close()
        abort(404)

    user = conn.execute("SELECT * FROM users WHERE id = ?", (session["user_id"],)).fetchone()

    existing_order = conn.execute("""
        SELECT * FROM orders
        WHERE book_id = ? AND user_id = ?
        ORDER BY id DESC LIMIT 1
    """, (book_id, session["user_id"])).fetchone()

    checkout_summary = build_checkout_summary(book)

    if request.method == "POST":
        customer_name = request.form.get("customer_name", "").strip()
        customer_email = request.form.get("customer_email", "").strip()
        if not customer_name or not customer_email:
            flash("Please fill customer details.", "danger")
            conn.close()
            return render_template("checkout.html", book=book, user=user, existing_order=existing_order, checkout_summary=checkout_summary)

        tracking_code = f"LB-{uuid.uuid4().hex[:8].upper()}"
        conn.execute("""
            INSERT INTO orders (
                book_id, user_id, customer_name, customer_email,
                status, total_amount, created_at, tracking_code
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            book_id,
            session["user_id"],
            customer_name,
            customer_email,
            "Paid - Processing",
            float(checkout_summary["total_price"]),
            datetime.utcnow().isoformat(),
            tracking_code
        ))
        conn.commit()
        conn.close()

        flash("Mock checkout completed. Order placed successfully.", "success")
        return redirect(url_for("dashboard"))

    conn.close()
    return render_template("checkout.html", book=book, user=user, existing_order=existing_order, checkout_summary=checkout_summary)


@app.template_filter("pretty_date")
def pretty_date(value):
    if not value:
        return ""
    try:
        dt = datetime.fromisoformat(value)
    except ValueError:
        return value
    return dt.strftime("%d %b %Y, %I:%M %p")


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
