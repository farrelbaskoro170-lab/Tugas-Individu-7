from flask_wtf import FlaskForm
from wtforms import (
    IntegerField,
    PasswordField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    InputRequired,
    Length,
    NumberRange,
    Optional,
    Regexp,
)


class RegisterForm(FlaskForm):
    """Account Registration Form required before accessing the Pre-Order system."""

    nama_lengkap = StringField(
        "Nama Lengkap",
        validators=[
            DataRequired(message="Nama lengkap wajib diisi."),
            Length(
                min=3,
                max=60,
                message="Nama lengkap harus antara 3 hingga 60 karakter.",
            ),
        ],
    )
    email = StringField(
        "Email Akun",
        validators=[
            DataRequired(message="Email wajib diisi."),
            Email(message="Masukkan alamat email yang valid (contoh: nama@domain.com)."),
        ],
    )
    no_hp = StringField(
        "Nomor WhatsApp / HP",
        validators=[
            DataRequired(message="Nomor HP wajib diisi."),
            Regexp(
                r"^08[0-9]{8,12}$",
                message="Nomor HP harus diawali 08 dan terdiri dari 10-14 digit angka.",
            ),
        ],
    )
    password = PasswordField(
        "Password",
        validators=[
            DataRequired(message="Password wajib diisi."),
            Length(
                min=6,
                max=64,
                message="Password minimal 6 karakter.",
            ),
        ],
    )
    konfirmasi_password = PasswordField(
        "Konfirmasi Password",
        validators=[
            DataRequired(message="Konfirmasi password wajib diisi."),
            EqualTo("password", message="Konfirmasi password tidak cocok."),
        ],
    )
    submit = SubmitField("Daftar Akun & Lanjut ke Pre-Order")


class LoginForm(FlaskForm):
    """Login Form for existing registered buyer accounts."""

    email = StringField(
        "Email Akun",
        validators=[
            DataRequired(message="Email wajib diisi."),
            Email(message="Masukkan alamat email yang valid."),
        ],
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired(message="Password wajib diisi.")],
    )
    submit = SubmitField("Masuk ke Sistem Pre-Order")


class PreOrderForm(FlaskForm):
    """Public Pre-Order / Unit Reservation Form (Form 1, requires registered session)."""

    nama_pemesan = StringField(
        "Nama Pemesan",
        validators=[
            DataRequired(message="Nama pemesan wajib diisi."),
            Length(
                min=3,
                max=50,
                message="Nama pemesan harus antara 3 hingga 50 karakter.",
            ),
        ],
    )
    email = StringField(
        "Email Aktif",
        validators=[
            DataRequired(message="Email wajib diisi."),
            Email(message="Masukkan alamat email yang valid (contoh: nama@domain.com)."),
        ],
    )
    model_hp = SelectField(
        "Model Smartphone / Perangkat",
        choices=[],
        validators=[DataRequired(message="Pilih model perangkat terlebih dahulu.")],
    )
    jumlah_unit = IntegerField(
        "Jumlah Unit",
        default=1,
        validators=[
            DataRequired(message="Jumlah unit wajib diisi."),
            NumberRange(min=1, max=5, message="Jumlah unit harus antara 1 hingga 5 unit."),
        ],
    )
    kode_promo = StringField(
        "Kode Promo (Opsional)",
        validators=[
            Optional(),
            Regexp(
                r"^[A-Z0-9]{4,10}$",
                message="Kode promo harus 4-10 huruf kapital/angka tanpa spasi (contoh: STAR2026).",
            ),
        ],
    )
    catatan = TextAreaField(
        "Catatan Pengiriman / Store Pickup (Opsional)",
        validators=[
            Optional(),
            Length(max=150, message="Catatan maksimal 150 karakter."),
        ],
    )
    submit = SubmitField("Kirim Pre-Order")


class TambahProdukForm(FlaskForm):
    """Admin Add Smartphone Inventory Form (Form 2)."""

    nama_produk = StringField(
        "Nama Seri / Produk",
        validators=[
            DataRequired(message="Nama seri produk wajib diisi."),
            Length(
                min=3,
                max=60,
                message="Nama produk harus antara 3 hingga 60 karakter.",
            ),
        ],
    )
    brand = SelectField(
        "Kategori Brand",
        choices=[
            ("Flagship Pro", "Flagship Pro"),
            ("Foldables", "Foldables"),
            ("Limited Edition", "Limited Edition"),
            ("Accessories", "Accessories"),
        ],
        validators=[DataRequired(message="Kategori brand wajib dipilih.")],
    )
    harga = IntegerField(
        "Harga (Rp)",
        validators=[
            DataRequired(message="Harga unit wajib diisi."),
            NumberRange(
                min=500000,
                max=50000000,
                message="Harga harus antara Rp 500.000 hingga Rp 50.000.000.",
            ),
        ],
    )
    stok = IntegerField(
        "Stok Unit",
        validators=[
            # InputRequired allows 0 as valid stock while still rejecting blank input.
            InputRequired(message="Stok unit wajib diisi."),
            NumberRange(
                min=0,
                max=500,
                message="Stok unit harus bernilai antara 0 hingga 500.",
            ),
        ],
    )
    spesifikasi = TextAreaField(
        "Spesifikasi Utama",
        validators=[
            DataRequired(message="Spesifikasi wajib diisi."),
            Length(
                min=10,
                max=300,
                message="Spesifikasi harus antara 10 hingga 300 karakter.",
            ),
        ],
    )
    submit = SubmitField("Tambah ke Katalog")
