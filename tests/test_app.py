import re
import unittest

from app import PRODUCTS, PREORDERS, USERS, app, reset_store


def extract_csrf_token(html: str) -> str:
    match = re.search(
        r'<input[^>]*name="csrf_token"[^>]*value="([^"]+)"', html
    )
    if not match:
        match = re.search(
            r'<input[^>]*value="([^"]+)"[^>]*name="csrf_token"', html
        )
    assert match is not None, "CSRF token hidden input not found in form HTML"
    return match.group(1)


class BlackStarGadgetTestCase(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        reset_store()
        self.client = app.test_client()

    def register_and_login_buyer(
        self,
        nama="Budi Santoso",
        email="budi@mail.com",
        no_hp="081234567890",
        password="password123",
        next_query="",
    ):
        url = f"/daftar{next_query}"
        get_resp = self.client.get(url)
        csrf = extract_csrf_token(get_resp.get_data(as_text=True))
        return self.client.post(
            url,
            data={
                "csrf_token": csrf,
                "next": "/preorder",
                "nama_lengkap": nama,
                "email": email,
                "no_hp": no_hp,
                "password": password,
                "konfirmasi_password": password,
            },
            follow_redirects=False,
        )

    def test_tc02_secret_key_and_home_render(self):
        self.assertTrue(app.config.get("SECRET_KEY"))
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        html = resp.get_data(as_text=True)
        self.assertIn("BLACK STAR GADGET", html)
        self.assertIn("Daftar Akun Pembeli", html)
        self.assertIn("LIMITED EDITION", html)
        self.assertNotIn("\u2014", html)

    def test_preorder_requires_account_registration_first(self):
        # Unauthenticated GET /preorder redirects to /daftar preserving target model
        resp = self.client.get("/preorder?model=Black+Star+Pro+16", follow_redirects=False)
        self.assertEqual(resp.status_code, 302)
        self.assertIn("/daftar", resp.headers["Location"])

        # Follow redirect shows warning banner on registration page
        redirected = self.client.get(resp.headers["Location"]).get_data(as_text=True)
        self.assertIn("Silakan daftar akun atau login terlebih dahulu", redirected)

    def test_register_validation_success_logout_and_login_flow(self):
        # Invalid registration fields retain valid inputs and show inline errors
        get_reg = self.client.get("/daftar")
        csrf_reg = extract_csrf_token(get_reg.get_data(as_text=True))
        bad_reg = self.client.post(
            "/daftar",
            data={
                "csrf_token": csrf_reg,
                "nama_lengkap": "Al",
                "email": "budi@mail.com",
                "no_hp": "12345",
                "password": "123",
                "konfirmasi_password": "456",
            },
        )
        self.assertEqual(bad_reg.status_code, 200)
        bad_html = bad_reg.get_data(as_text=True)
        self.assertIn("Nama lengkap harus antara 3 hingga 60 karakter.", bad_html)
        self.assertIn('value="budi@mail.com"', bad_html)
        self.assertIn("Nomor HP harus diawali 08", bad_html)
        self.assertIn("Password minimal 6 karakter.", bad_html)
        self.assertIn("Konfirmasi password tidak cocok.", bad_html)

        # Valid registration stores hashed password, logs in session, and PRG redirects to /preorder
        ok_reg = self.register_and_login_buyer(
            next_query="?next=/preorder%3Fmodel%3DBlack%2BStar%2BPro%2B16"
        )
        self.assertEqual(ok_reg.status_code, 302)
        self.assertIn("budi@mail.com", USERS)
        self.assertNotEqual(USERS["budi@mail.com"]["password_hash"], "password123")

        # Authenticated /preorder now loads 200 with pre-filled buyer name & email
        po_resp = self.client.get("/preorder")
        self.assertEqual(po_resp.status_code, 200)
        po_html = po_resp.get_data(as_text=True)
        self.assertIn("Budi Santoso", po_html)
        self.assertIn("budi@mail.com", po_html)

        # Duplicate email registration is rejected cleanly
        dup_reg = self.register_and_login_buyer()
        self.assertEqual(dup_reg.status_code, 200)
        self.assertIn("Email ini sudah terdaftar", dup_reg.get_data(as_text=True))

        # Logout requires CSRF (missing CSRF -> 400), valid CSRF clears session & gates /preorder again
        self.assertEqual(self.client.post("/logout").status_code, 400)
        po_csrf = extract_csrf_token(po_html)
        out_resp = self.client.post("/logout", data={"csrf_token": po_csrf}, follow_redirects=False)
        self.assertEqual(out_resp.status_code, 302)
        self.assertEqual(self.client.get("/preorder", follow_redirects=False).status_code, 302)

        # Wrong password login rejected; valid password unlocks /preorder again
        login_get = self.client.get("/login")
        login_csrf = extract_csrf_token(login_get.get_data(as_text=True))
        bad_login = self.client.post(
            "/login",
            data={
                "csrf_token": login_csrf,
                "email": "budi@mail.com",
                "password": "wrong-password",
            },
        )
        self.assertEqual(bad_login.status_code, 200)
        self.assertIn("Email atau password tidak sesuai", bad_login.get_data(as_text=True))

        ok_login = self.client.post(
            "/login",
            data={
                "csrf_token": login_csrf,
                "next": "/preorder",
                "email": "budi@mail.com",
                "password": "password123",
            },
            follow_redirects=False,
        )
        self.assertEqual(ok_login.status_code, 302)
        self.assertEqual(self.client.get("/preorder").status_code, 200)

    def test_tc08_csrf_present_on_all_forms(self):
        self.register_and_login_buyer()
        for route in ("/daftar", "/login", "/preorder", "/admin/produk"):
            resp = self.client.get(route)
            self.assertEqual(resp.status_code, 200)
            html = resp.get_data(as_text=True)
            token = extract_csrf_token(html)
            self.assertTrue(len(token) > 10)
            self.assertNotIn("\u2014", html)

    def test_tc09_missing_or_tampered_csrf_rejected(self):
        for route in ("/daftar", "/login", "/preorder", "/admin/produk"):
            resp = self.client.post(route, data={"csrf_token": "tampered-token"})
            self.assertEqual(resp.status_code, 400)

    def test_tc10_to_tc15_preorder_validation_and_value_retention(self):
        self.register_and_login_buyer()
        get_resp = self.client.get("/preorder")
        csrf = extract_csrf_token(get_resp.get_data(as_text=True))

        # TC-10: Empty submission triggers errors on required fields
        resp_empty = self.client.post("/preorder", data={"csrf_token": csrf})
        self.assertEqual(resp_empty.status_code, 200)
        html_empty = resp_empty.get_data(as_text=True)
        self.assertIn("Nama pemesan wajib diisi.", html_empty)
        self.assertIn("Email wajib diisi.", html_empty)
        self.assertIn("is-invalid", html_empty)

        # TC-11 to TC-14: Invalid fields show inline errors, valid email preserved
        resp_invalid = self.client.post(
            "/preorder",
            data={
                "csrf_token": csrf,
                "nama_pemesan": "Al",
                "email": "budi@mail.com",
                "model_hp": PRODUCTS[0]["nama"],
                "jumlah_unit": "6",
                "kode_promo": "promo salah",
            },
        )
        self.assertEqual(resp_invalid.status_code, 200)
        html_invalid = resp_invalid.get_data(as_text=True)
        self.assertIn("Nama pemesan harus antara 3 hingga 50 karakter.", html_invalid)
        self.assertIn('value="budi@mail.com"', html_invalid)
        self.assertIn("Jumlah unit harus antara 1 hingga 5 unit.", html_invalid)
        self.assertIn("Kode promo harus 4-10 huruf kapital/angka", html_invalid)

        # TC-12: Invalid email format
        resp_email = self.client.post(
            "/preorder",
            data={
                "csrf_token": csrf,
                "nama_pemesan": "Budi Santoso",
                "email": "budi-tanpa-domain",
                "model_hp": PRODUCTS[0]["nama"],
                "jumlah_unit": "1",
                "kode_promo": "",
            },
        )
        self.assertIn("Masukkan alamat email yang valid", resp_email.get_data(as_text=True))

        # TC-15: Optional empty promo code succeeds with PRG 302
        resp_optional = self.client.post(
            "/preorder",
            data={
                "csrf_token": csrf,
                "nama_pemesan": "Budi Santoso",
                "email": "budi@mail.com",
                "model_hp": PRODUCTS[0]["nama"],
                "jumlah_unit": "1",
                "kode_promo": "",
            },
            follow_redirects=False,
        )
        self.assertEqual(resp_optional.status_code, 302)
        self.assertEqual(len(PREORDERS), 1)

    def test_tc16_tc21_tc22_preorder_prg_and_single_flash(self):
        self.register_and_login_buyer(nama="Siti Rahmawati", email="siti@example.com")
        get_resp = self.client.get("/preorder?model=Black+Star+Pro+16")
        html_get = get_resp.get_data(as_text=True)
        self.assertIn("selected", html_get)
        csrf = extract_csrf_token(html_get)

        post_resp = self.client.post(
            "/preorder",
            data={
                "csrf_token": csrf,
                "nama_pemesan": "Siti Rahmawati",
                "email": "siti@example.com",
                "model_hp": "Black Star Pro 16",
                "jumlah_unit": "2",
                "kode_promo": "STAR2026",
            },
            follow_redirects=False,
        )
        self.assertEqual(post_resp.status_code, 302)
        self.assertTrue(post_resp.headers["Location"].endswith("/preorder"))

        after_redirect = self.client.get("/preorder").get_data(as_text=True)
        self.assertIn("Siti Rahmawati", after_redirect)
        self.assertIn("berhasil dicatat", after_redirect)

        refresh_resp = self.client.get("/preorder").get_data(as_text=True)
        self.assertNotIn("berhasil dicatat", refresh_resp)
        self.assertEqual(len(PREORDERS), 1)

    def test_tc17_to_tc20_admin_produk_validation_and_catalog_sync(self):
        self.register_and_login_buyer()
        get_resp = self.client.get("/admin/produk")
        csrf = extract_csrf_token(get_resp.get_data(as_text=True))

        resp_bad = self.client.post(
            "/admin/produk",
            data={
                "csrf_token": csrf,
                "nama_produk": "Black Star Ultra V3",
                "brand": "Flagship Pro",
                "harga": "15000",
                "stok": "-2",
                "spesifikasi": "Pendek",
            },
        )
        self.assertEqual(resp_bad.status_code, 200)
        html_bad = resp_bad.get_data(as_text=True)
        self.assertIn('value="Black Star Ultra V3"', html_bad)
        self.assertIn("Harga harus antara Rp 500.000", html_bad)
        self.assertIn("Stok unit harus bernilai antara 0 hingga 500.", html_bad)
        self.assertIn("Spesifikasi harus antara 10 hingga 300 karakter.", html_bad)

        resp_zero_stock = self.client.post(
            "/admin/produk",
            data={
                "csrf_token": csrf,
                "nama_produk": "Black Star Prototype Zero",
                "brand": "Limited Edition",
                "harga": "12000000",
                "stok": "0",
                "spesifikasi": "Edisi pratinjau kolektor 12GB/256GB matte titanium.",
            },
            follow_redirects=False,
        )
        self.assertEqual(resp_zero_stock.status_code, 302)

        resp_ok = self.client.post(
            "/admin/produk",
            data={
                "csrf_token": csrf,
                "nama_produk": "Black Star Ultra V3",
                "brand": "Flagship Pro",
                "harga": "14999000",
                "stok": "12",
                "spesifikasi": "6.8 inch LTPO 144Hz, Snapdragon 8 Elite, 16GB/512GB.",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp_ok.status_code, 200)
        self.assertIn("berhasil ditambahkan ke katalog", resp_ok.get_data(as_text=True))

        catalog_html = self.client.get("/").get_data(as_text=True)
        preorder_html = self.client.get("/preorder").get_data(as_text=True)
        self.assertIn("Black Star Ultra V3", catalog_html)
        self.assertIn("Black Star Ultra V3", preorder_html)

    def test_static_assets_landmarks_and_accessibility_gates(self):
        self.register_and_login_buyer()
        for route in ("/", "/daftar", "/login", "/preorder", "/admin/produk"):
            resp = self.client.get(route)
            self.assertEqual(resp.status_code, 200)
            html = resp.get_data(as_text=True)

            self.assertNotIn("\u2014", html)
            self.assertIn('<html lang="id">', html)
            self.assertIn("<header", html)
            self.assertIn("<nav", html)
            self.assertIn("<main", html)
            self.assertIn("<footer", html)
            self.assertEqual(len(re.findall(r"<h1\b", html)), 1, f"Expected 1 h1 on {route}")
            self.assertNotIn("user-scalable=no", html)
            self.assertNotIn("maximum-scale=1", html)

            for asset in set(re.findall(r'/static/[^"\'\s>]+', html)):
                with self.client.get(asset) as asset_resp:
                    self.assertEqual(asset_resp.status_code, 200, f"Missing asset {asset}")
                    self.assertGreater(len(asset_resp.data), 0)

            for img_tag in re.findall(r"<img\b[^>]*>", html, flags=re.DOTALL):
                self.assertIn("alt=", img_tag)
                self.assertIn("width=", img_tag)
                self.assertIn("height=", img_tag)

        home_html = self.client.get("/").get_data(as_text=True)
        hero_match = re.search(r'<img\b[^>]*id="heroSlideImg"[^>]*>', home_html, flags=re.DOTALL)
        self.assertIsNotNone(hero_match)
        self.assertIn('fetchpriority="high"', hero_match.group(0))
        self.assertNotIn('loading="lazy"', hero_match.group(0))


if __name__ == "__main__":
    unittest.main()
