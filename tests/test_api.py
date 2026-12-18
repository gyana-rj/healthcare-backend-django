from rest_framework import status
from rest_framework.test import APITestCase


class HealthcareAPITests(APITestCase):
    password = "S3cure!Passw0rd"

    def register_and_login(self, email="alice@example.com", name="Alice"):
        r = self.client.post("/api/auth/register/", {"name": name, "email": email, "password": self.password})
        self.assertEqual(r.status_code, status.HTTP_201_CREATED, r.data)
        r = self.client.post("/api/auth/login/", {"email": email, "password": self.password})
        self.assertEqual(r.status_code, status.HTTP_200_OK, r.data)
        return r.data["tokens"]["access"]

    def auth(self, token):
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def make_patient(self, **kw):
        data = {"name": "John Doe", "date_of_birth": "1990-05-01", "gender": "male", "phone": "+91 9876543210"}
        data.update(kw)
        r = self.client.post("/api/patients/", data)
        self.assertEqual(r.status_code, 201, r.data)
        return r.data

    def make_doctor(self, **kw):
        data = {"name": "Smith", "specialization": "Cardiology", "email": "smith@hosp.com", "years_of_experience": 10}
        data.update(kw)
        r = self.client.post("/api/doctors/", data)
        self.assertEqual(r.status_code, 201, r.data)
        return r.data

    # --- auth ----------------------------------------------------------
    def test_register_validation(self):
        r = self.client.post("/api/auth/register/", {"name": "", "email": "bad", "password": "123"})
        self.assertEqual(r.status_code, 400)
        self.assertFalse(r.data["success"])
        self.register_and_login()
        r = self.client.post("/api/auth/register/", {"name": "A", "email": "ALICE@example.com", "password": self.password})
        self.assertEqual(r.status_code, 400)

    def test_login_wrong_password(self):
        self.register_and_login()
        r = self.client.post("/api/auth/login/", {"email": "alice@example.com", "password": "nope"})
        self.assertEqual(r.status_code, 400)

    def test_endpoints_require_auth(self):
        for url in ("/api/patients/", "/api/doctors/", "/api/mappings/"):
            self.assertEqual(self.client.get(url).status_code, 401)

    # --- patients ------------------------------------------------------
    def test_patient_crud_and_isolation(self):
        self.auth(self.register_and_login())
        p = self.make_patient()
        self.assertEqual(self.client.get("/api/patients/").data.__len__(), 1)
        self.assertEqual(self.client.get(f"/api/patients/{p['id']}/").data["name"], "John Doe")

        r = self.client.put(f"/api/patients/{p['id']}/", {"name": "Jane Doe", "date_of_birth": "1991-01-01", "gender": "female"})
        self.assertEqual(r.status_code, 200, r.data)
        self.assertEqual(r.data["name"], "Jane Doe")

        r = self.client.post("/api/patients/", {"name": "X", "date_of_birth": "2999-01-01", "gender": "male"})
        self.assertEqual(r.status_code, 400)

        # Another user can't see or touch it
        self.auth(self.register_and_login("bob@example.com", "Bob"))
        self.assertEqual(len(self.client.get("/api/patients/").data), 0)
        self.assertEqual(self.client.get(f"/api/patients/{p['id']}/").status_code, 404)
        self.assertEqual(self.client.delete(f"/api/patients/{p['id']}/").status_code, 404)

    def test_patient_delete(self):
        self.auth(self.register_and_login())
        p = self.make_patient()
        self.assertEqual(self.client.delete(f"/api/patients/{p['id']}/").status_code, 204)
        self.assertEqual(self.client.get(f"/api/patients/{p['id']}/").status_code, 404)

    # --- doctors -------------------------------------------------------
    def test_doctor_crud_and_permissions(self):
        self.auth(self.register_and_login())
        d = self.make_doctor()
        r = self.client.post("/api/doctors/", {"name": "Dup", "specialization": "X", "email": "smith@hosp.com"})
        self.assertEqual(r.status_code, 400)

        r = self.client.put(f"/api/doctors/{d['id']}/", {"name": "Smith", "specialization": "Neurology", "email": "smith@hosp.com"})
        self.assertEqual(r.status_code, 200, r.data)
        self.assertEqual(r.data["specialization"], "Neurology")

        # Other user: can read, cannot modify
        self.auth(self.register_and_login("bob@example.com", "Bob"))
        self.assertEqual(len(self.client.get("/api/doctors/").data), 1)
        self.assertEqual(self.client.get(f"/api/doctors/{d['id']}/").status_code, 200)
        self.assertEqual(self.client.delete(f"/api/doctors/{d['id']}/").status_code, 403)

    # --- mappings ------------------------------------------------------
    def test_mappings(self):
        self.auth(self.register_and_login())
        p = self.make_patient()
        d1 = self.make_doctor()
        d2 = self.make_doctor(name="Lee", email="lee@hosp.com", specialization="Dermatology")

        r1 = self.client.post("/api/mappings/", {"patient": p["id"], "doctor": d1["id"]})
        self.assertEqual(r1.status_code, 201, r1.data)
        r2 = self.client.post("/api/mappings/", {"patient": p["id"], "doctor": d2["id"]})
        self.assertEqual(r2.status_code, 201, r2.data)

        dup = self.client.post("/api/mappings/", {"patient": p["id"], "doctor": d1["id"]})
        self.assertEqual(dup.status_code, 400)
        bad = self.client.post("/api/mappings/", {"patient": 9999, "doctor": d1["id"]})
        self.assertEqual(bad.status_code, 400)

        self.assertEqual(len(self.client.get("/api/mappings/").data), 2)
        r = self.client.get(f"/api/mappings/{p['id']}/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.data["doctors"]), 2)

        self.assertEqual(self.client.delete(f"/api/mappings/{r1.data['id']}/").status_code, 204)
        self.assertEqual(len(self.client.get(f"/api/mappings/{p['id']}/").data["doctors"]), 1)

        # Other user can't map to someone else's patient or see mappings
        self.auth(self.register_and_login("bob@example.com", "Bob"))
        self.assertEqual(self.client.post("/api/mappings/", {"patient": p["id"], "doctor": d1["id"]}).status_code, 400)
        self.assertEqual(len(self.client.get("/api/mappings/").data), 0)
        self.assertEqual(self.client.get(f"/api/mappings/{p['id']}/").status_code, 404)
        self.assertEqual(self.client.delete(f"/api/mappings/{r2.data['id']}/").status_code, 404)
