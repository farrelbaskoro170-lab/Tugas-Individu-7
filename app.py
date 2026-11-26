from datetime import datetime
from functools import wraps
import os

from flask import Flask, flash, redirect, render_template, request, session, url_for
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import check_password_hash, generate_password_hash

from forms import LoginForm, PreOrderForm, RegisterForm, TambahProdukForm

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "bsg-monochrome-secret-2026")
csrf = CSRFProtect(app)


CATEGORIES = [
    {
        "slug": "Limited Edition",
        "label": "LIMITED EDITION",
        "subtitle": "Ceramic & Studio Drop",
        "image": "img/phone-obsidian.svg",
    },
    {
        "slug": "Flagship Pro",
        "label": "FLAGSHIP PRO",
        "subtitle": "Periscope & 144Hz LTPO",
        "image": "img/phone-pro.svg",
    },
    {
        "slug": "Foldables",
        "label": "FOLDABLES",
        "subtitle": "Zero-Gap Hinge Series",
        "image": "img/phone-fold.svg",
    },
    {
        "slug": "Accessories",
        "label": "ACCESSORIES",
        "subtitle": "Planar Audio & GaN Power",
        "image": "img/acc-buds.svg",
    },
]

CATEGORY_DEFAULT_IMAGES = {cat["slug"]: cat["image"] for cat in CATEGORIES}

STORES = [
    {
        "name": "SURABAYA - TUNJUNGAN PLAZA",
        "city": "Surabaya",
        "address": "Tunjungan Plaza 6, Lt. 2 Unit 214, Jl. Basuki Rahmat",
        "hours": "10:00 - 22:00 WIB",
    },
    {
        "name": "JAKARTA - GRAND INDONESIA",
        "city": "Jakarta Pusat",
        "address": "East Mall Lt. 1 Unit EM-108, Jl. M.H. Thamrin No. 1",
        "hours": "10:00 - 22:00 WIB",
    },
    {
        "name": "JAKARTA - SENAYAN CITY",
        "city": "Jakarta Selatan",
        "address": "Crystal Lagoon Lt. 3 Unit 3-12, Jl. Asia Afrika Lot 19",
        "hours": "10:00 - 22:00 WIB",
    },
    {
        "name": "BANDUNG - PARIS VAN JAVA",
        "city": "Bandung",
        "address": "Glamour Level Unit GL-09, Jl. Sukajadi No. 131",
        "hours": "10:00 - 21:30 WIB",
    },
    {
        "name": "YOGYAKARTA - PLAZA AMBARRUKMO",
        "city": "Yogyakarta",
        "address": "Ground Floor Unit A-17, Jl. Laksda Adisucipto",
        "hours": "10:00 - 22:00 WIB",
    },
    {
        "name": "BALI - BEACHWALK KUTA",
        "city": "Badung, Bali",
        "address": "Level 1 Ocean Deck Unit 1-24, Jl. Pantai Kuta",
        "hours": "10:00 - 22:30 WITA",
    },
    {
        "name": "MEDAN - SUN PLAZA",
        "city": "Medan",
        "address": "Level 2 Unit B-15, Jl. KH. Zainul Arifin No. 7",
        "hours": "10:00 - 22:00 WIB",
    },
    {
        "name": "SEMARANG - PARAGON MALL",
        "city": "Semarang",
        "address": "Upper Ground Unit UG-06, Jl. Pemuda No. 118",
        "hours": "10:00 - 21:30 WIB",
    },
    {
        "name": "MAKASSAR - TRANS STUDIO",
        "city": "Makassar",
        "address": "Ground Floor Unit G-31, Jl. Metro Tanjung Bunga",
        "hours": "10:00 - 22:00 WITA",
    },
]

INITIAL_PRODUCTS = [
    {
        "id": 1,
        "nama": "Black Star One Obsidian",
        "brand": "Limited Edition",
        "harga": 18999000,
        "stok": 8,
        "spesifikasi": "6.8\" LTPO AMOLED 120Hz, Snapdragon 8 Elite, 16GB/512GB, Ceramic Matte Back",
        "image": "img/phone-obsidian.svg",
        "badge": "STUDIO DROP",
    },
    {
        "id": 2,
        "nama": "Black Star X1 Studio",
        "brand": "Limited Edition",
        "harga": 16499000,
        "stok": 12,
        "spesifikasi": "6.7\" Flat OLED 120Hz, Dual 50MP Monochrome Optics, 5400mAh Silicon Carbon",
        "image": "img/phone-studio.svg",
        "badge": "LIMITED",
    },
    {
        "id": 3,
        "nama": "Black Star Pro 16",
        "brand": "Flagship Pro",
        "harga": 14999000,
        "stok": 24,
        "spesifikasi": "6.7\" 1.5K LTPO 144Hz, 12GB/256GB, Periscope 5x Telephoto, 100W Flash Charge",
        "image": "img/phone-pro.svg",
        "badge": "FLAGSHIP",
    },
    {
        "id": 4,
        "nama": "Black Star Pro Mini",
        "brand": "Flagship Pro",
        "harga": 11799000,
        "stok": 19,
        "spesifikasi": "6.1\" Compact OLED 120Hz, 12GB/256GB, Grade-5 Titanium Frame, IP68",
        "image": "img/phone-mini.svg",
        "badge": "COMPACT",
    },
    {
        "id": 5,
        "nama": "Black Star Fold V2",
        "brand": "Foldables",
        "harga": 24999000,
        "stok": 6,
        "spesifikasi": "7.9\" Dual-Layer Foldable AMOLED + 6.4\" Cover, Zero-Gap Titanium Hinge, 16GB/1TB",
        "image": "img/phone-fold.svg",
        "badge": "FOLDABLE",
    },
    {
        "id": 6,
        "nama": "Black Star Flip Noir",
        "brand": "Foldables",
        "harga": 15499000,
        "stok": 14,
        "spesifikasi": "6.8\" Clamshell OLED + 3.6\" Quick Cover Display, 50MP FlexCam, 4500mAh",
        "image": "img/phone-flip.svg",
        "badge": "CLAMSHELL",
    },
    {
        "id": 7,
        "nama": "Black Star Buds Core",
        "brand": "Accessories",
        "harga": 2299000,
        "stok": 40,
        "spesifikasi": "Dual-Driver Planar ANC, 48dB Active Cancellation, Matte Pebble Case, 38h Battery",
        "image": "img/acc-buds.svg",
        "badge": "AUDIO",
    },
    {
        "id": 8,
        "nama": "Black Star MagDock 65W",
        "brand": "Accessories",
        "harga": 1499000,
        "stok": 35,
        "spesifikasi": "65W GaN Qi2 Magnetic Desk Stand, Anodized Aluminum, Braided USB-C Cable",
        "image": "img/acc-dock.svg",
        "badge": "POWER",
    },
]


def create_initial_state():
    """Return fresh in-memory catalog, order, and user stores."""
    return [dict(item) for item in INITIAL_PRODUCTS], [], {}


PRODUCTS, PREORDERS, USERS = create_initial_state()


def reset_store():
    """Reset in-memory state cleanly for isolated test runs."""
    PRODUCTS[:], PREORDERS[:] = [dict(item) for item in INITIAL_PRODUCTS], []
    USERS.clear()


def _safe_next_url(candidate: str | None) -> str:
    """Allow only relative single-slash local paths to block open redirects."""
    if candidate and candidate.startswith("/") and not candidate.startswith("//"):
        return candidate
    return url_for("preorder")


def login_required_po(view_func):
    """Require an authenticated registered buyer session before opening Pre-Order."""

    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if "user" not in session:
            flash(
                "Silakan daftar akun atau login terlebih dahulu untuk mengakses sistem Pre-Order.",
                "warning",
            )
            requested_target = request.full_path.rstrip("?")
            return redirect(url_for("daftar", next=_safe_next_url(requested_target)))
        return view_func(*args, **kwargs)

    return wrapped


@app.template_filter("rupiah")
def format_rupiah(value: int) -> str:
    """Format integer price into Indonesian Rupiah display string."""
    return f"Rp {int(value):,}".replace(",", ".")


@app.context_processor
def inject_globals():
    """Share live catalog, pre-order counts, and signed-in user across templates."""
    return {
        "preorder_count": len(PREORDERS),
        "catalog_count": len(PRODUCTS),
        "nav_categories": CATEGORIES,
        "current_user": session.get("user"),
        "registered_count": len(USERS),
    }


@app.route("/")
def index():
    """Render public monochrome editorial smartphone catalog."""
    active_category = request.args.get("kategori", "").strip()
    featured_slides = PRODUCTS[:3]
    return render_template(
        "index.html",
        products=PRODUCTS,
        categories=CATEGORIES,
        featured_slides=featured_slides,
        stores=STORES,
        active_category=active_category,
    )


@app.route("/daftar", methods=["GET", "POST"])
def daftar():
    """Account registration gate that activates the Pre-Order (PO) session."""
    next_url = _safe_next_url(request.args.get("next") or request.form.get("next"))
    form = RegisterForm()

    if form.validate_on_submit():
        email_key = form.email.data.strip().lower()
        if email_key in USERS:
            form.email.errors.append("Email ini sudah terdaftar. Silakan login.")
        else:
            user_record = {
                "nama": form.nama_lengkap.data.strip(),
                "email": email_key,
                "no_hp": form.no_hp.data.strip(),
                "password_hash": generate_password_hash(form.password.data),
                "created_at": datetime.now().strftime("%d %b %Y, %H:%M"),
            }
            USERS[email_key] = user_record
            session["user"] = {
                "nama": user_record["nama"],
                "email": user_record["email"],
                "no_hp": user_record["no_hp"],
            }
            flash(
                f"Akun {user_record['nama']} berhasil terdaftar. Sistem Pre-Order kini aktif untuk Anda.",
                "success",
            )
            return redirect(next_url)

    return render_template(
        "auth.html",
        mode="daftar",
        form=form,
        next_url=next_url,
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    """Buyer account login route to resume Pre-Order (PO) access."""
    next_url = _safe_next_url(request.args.get("next") or request.form.get("next"))
    form = LoginForm()

    if form.validate_on_submit():
        email_key = form.email.data.strip().lower()
        user_record = USERS.get(email_key)
        if not user_record or not check_password_hash(
            user_record["password_hash"], form.password.data
        ):
            flash("Email atau password tidak sesuai. Pastikan akun sudah terdaftar.", "danger")
        else:
            session["user"] = {
                "nama": user_record["nama"],
                "email": user_record["email"],
                "no_hp": user_record["no_hp"],
            }
            flash(
                f"Login berhasil. Selamat datang kembali, {user_record['nama']}.",
                "success",
            )
            return redirect(next_url)

    return render_template(
        "auth.html",
        mode="login",
        form=form,
        next_url=next_url,
    )


@app.route("/logout", methods=["POST"])
def logout():
    """CSRF-protected logout clearing active Pre-Order buyer session."""
    session.pop("user", None)
    flash("Anda telah keluar dari akun pembeli.", "success")
    return redirect(url_for("index"))


@app.route("/preorder", methods=["GET", "POST"])
@login_required_po
def preorder():
    """Form 1 (Authenticated Buyer): Pre-Order / Unit Reservation with Flask-WTF & PRG."""
    form = PreOrderForm()
    form.model_hp.choices = [
        (p["nama"], f"{p['nama']} ({format_rupiah(p['harga'])})") for p in PRODUCTS
    ]

    if request.method == "GET":
        active_user = session["user"]
        form.nama_pemesan.data = active_user["nama"]
        form.email.data = active_user["email"]

        requested_model = request.args.get("model", "").strip()
        valid_models = {p["nama"] for p in PRODUCTS}
        if requested_model in valid_models:
            form.model_hp.data = requested_model
        requested_store = request.args.get("store", "").strip()
        if requested_store:
            form.catatan.data = f"Pickup di {requested_store}"

    if form.validate_on_submit():
        selected = next((p for p in PRODUCTS if p["nama"] == form.model_hp.data), None)
        unit_price = selected["harga"] if selected else 0
        order_entry = {
            "id": f"BSG-{len(PREORDERS) + 101}",
            "account_email": session["user"]["email"],
            "nama_pemesan": form.nama_pemesan.data.strip(),
            "email": form.email.data.strip(),
            "model_hp": form.model_hp.data,
            "jumlah_unit": form.jumlah_unit.data,
            "kode_promo": (form.kode_promo.data or "").strip() or "-",
            "catatan": (form.catatan.data or "").strip() or "-",
            "total_harga": unit_price * form.jumlah_unit.data,
            "waktu": datetime.now().strftime("%d %b %Y, %H:%M"),
        }
        PREORDERS.append(order_entry)
        flash(
            f"Pre-order {order_entry['id']} untuk {order_entry['model_hp']} "
            f"({order_entry['jumlah_unit']} unit) atas nama {order_entry['nama_pemesan']} berhasil dicatat.",
            "success",
        )
        return redirect(url_for("preorder"))

    return render_template(
        "preorder.html",
        form=form,
        preorders=list(reversed(PREORDERS)),
        products=PRODUCTS,
    )


@app.route("/admin/produk", methods=["GET", "POST"])
def admin_produk():
    """Form 2 (Admin): Add new smartphone / accessory to live catalog with PRG."""
    form = TambahProdukForm()

    if form.validate_on_submit():
        new_id = max((p["id"] for p in PRODUCTS), default=0) + 1
        brand = form.brand.data
        new_product = {
            "id": new_id,
            "nama": form.nama_produk.data.strip(),
            "brand": brand,
            "harga": form.harga.data,
            "stok": form.stok.data,
            "spesifikasi": form.spesifikasi.data.strip(),
            "image": CATEGORY_DEFAULT_IMAGES.get(brand, "img/phone-pro.svg"),
            "badge": "NEW ARRIVAL",
        }
        PRODUCTS.append(new_product)
        flash(
            f"Produk '{new_product['nama']}' kategori {new_product['brand']} berhasil ditambahkan ke katalog.",
            "success",
        )
        return redirect(url_for("admin_produk"))

    return render_template(
        "admin_produk.html",
        form=form,
        products=list(reversed(PRODUCTS)),
        preorders=list(reversed(PREORDERS)),
    )


if __name__ == "__main__":
    app.run(debug=True)
