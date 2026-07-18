import unittest
import os
import sys
import json
import time
import io
import subprocess
import requests
from PIL import Image

class TestAdminAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Path to root and config files
        cls.root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        cls.config_path = os.path.join(cls.root_dir, "config", "menu_config.json")
        cls.backup_path = os.path.join(cls.root_dir, "config", "menu_config.json.bak")
        
        # Backup the current configuration
        if os.path.exists(cls.config_path):
            with open(cls.config_path, 'r', encoding='utf-8') as f:
                cls.original_config = f.read()
            with open(cls.backup_path, 'w', encoding='utf-8') as f:
                f.write(cls.original_config)
        else:
            cls.original_config = None

        # Start Flask app.py in a background process
        cls.server_proc = subprocess.Popen(
            [sys.executable, os.path.join(cls.root_dir, "admin", "app.py")],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=cls.root_dir
        )
        
        # Wait for server to start
        time.sleep(2.0)
        cls.base_url = "http://127.0.0.1:5001/api"

    @classmethod
    def tearDownClass(cls):
        # Terminate Flask app
        cls.server_proc.terminate()
        try:
            cls.server_proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            cls.server_proc.kill()
            
        # Restore configuration
        if cls.original_config is not None:
            with open(cls.config_path, 'w', encoding='utf-8') as f:
                f.write(cls.original_config)
            if os.path.exists(cls.backup_path):
                os.remove(cls.backup_path)

    def test_01_health_check(self):
        response = requests.get(f"{self.base_url}/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok", "service": "admin-api"})

    def test_02_verify_password(self):
        # Correct password
        response = requests.post(f"{self.base_url}/auth/verify", json={"password": "1506"})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])
        
        # Incorrect password
        response = requests.post(f"{self.base_url}/auth/verify", json={"password": "wrong"})
        self.assertEqual(response.status_code, 401)
        self.assertFalse(response.json()["success"])

    def test_03_menu_crud_unauthorized(self):
        # GET menu without auth
        response = requests.get(f"{self.base_url}/menu")
        self.assertEqual(response.status_code, 401)
        
        # GET menu with invalid password
        response = requests.get(
            f"{self.base_url}/menu",
            headers={"Authorization": "Bearer wrong"}
        )
        self.assertEqual(response.status_code, 401)

    def test_04_menu_crud_authorized(self):
        headers = {"Authorization": "Bearer 1506"}
        
        # 1. GET all menu items
        response = requests.get(f"{self.base_url}/menu", headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])
        initial_count = len(response.json()["data"])
        
        # 2. POST new menu item
        new_item = {
            "id": "test_coffee",
            "name": "Test Espresso",
            "description": "Indahnya secangkir test.",
            "temp_type": "hot",
            "image": "coffee_hot.png",
            "rating": 5.0,
            "category": "Test"
        }
        response = requests.post(f"{self.base_url}/menu", json=new_item, headers=headers)
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.json()["success"])
        
        # Verify it was added
        response = requests.get(f"{self.base_url}/menu/test_coffee", headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["data"]["name"], "Test Espresso")
        
        # 3. PUT (update) menu item
        updates = {"rating": 4.9, "category": "Super Test"}
        response = requests.put(f"{self.base_url}/menu/test_coffee", json=updates, headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])
        self.assertEqual(response.json()["data"]["rating"], 4.9)
        self.assertEqual(response.json()["data"]["category"], "Super Test")
        
        # 4. DELETE menu item
        response = requests.delete(f"{self.base_url}/menu/test_coffee", headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])
        
        # Verify deleted
        response = requests.get(f"{self.base_url}/menu/test_coffee", headers=headers)
        self.assertEqual(response.status_code, 404)

    def test_05_weather_config_crud(self):
        headers = {"Authorization": "Bearer 1506"}
        
        # 1. GET all weather configs
        response = requests.get(f"{self.base_url}/weather-config", headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])
        
        # 2. GET specific weather rule
        response = requests.get(f"{self.base_url}/weather-config/rainy_stormy", headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])
        
        # 3. PUT (update) specific weather rule
        updated_rule = {
            "conditions": ["rainy", "stormy", "cloudy"],
            "temp_max": 23,
            "recommendations": ["ginger_coffee", "cafe_mocha", "espresso"]
        }
        response = requests.put(f"{self.base_url}/weather-config/rainy_stormy", json=updated_rule, headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])
        self.assertEqual(response.json()["data"]["temp_max"], 23)
        
        # 4. POST/PUT new weather rule
        new_rule = {
            "conditions": ["windy"],
            "temp_max": 20,
            "recommendations": ["espresso"]
        }
        response = requests.put(f"{self.base_url}/weather-config/windy_rule", json=new_rule, headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["data"]["conditions"], ["windy"])
        
        # 5. DELETE weather rule
        response = requests.delete(f"{self.base_url}/weather-config/windy_rule", headers=headers)
        self.assertEqual(response.status_code, 200)
        
        # Verify deleted
        response = requests.get(f"{self.base_url}/weather-config/windy_rule", headers=headers)
        self.assertEqual(response.status_code, 404)

    def test_06_upload_image_unauthorized(self):
        response = requests.post(f"{self.base_url}/upload/image")
        self.assertEqual(response.status_code, 401)

    def test_07_upload_image(self):
        headers = {"Authorization": "Bearer 1506"}
        
        img = Image.new('RGB', (800, 600), color='red')
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='PNG')
        img_bytes.seek(0)
        
        files = {'file': ('test_image.png', img_bytes, 'image/png')}
        response = requests.post(f"{self.base_url}/upload/image", files=files, headers=headers)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["success"])
        
        data = response.json()["data"]
        self.assertIn("filename", data)
        self.assertIn("path", data)
        self.assertTrue(data["filename"].endswith(".png"))
        
        assets_dir = os.path.join(self.root_dir, "assets", "images")
        uploaded_file = os.path.join(assets_dir, data["filename"])
        self.assertTrue(os.path.exists(uploaded_file))
        
        os.remove(uploaded_file)

    def test_08_upload_image_with_crop(self):
        headers = {"Authorization": "Bearer 1506"}
        
        img = Image.new('RGB', (1200, 800), color='blue')
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='PNG')
        img_bytes.seek(0)
        
        files = {'file': ('test_wide.png', img_bytes, 'image/png')}
        response = requests.post(f"{self.base_url}/upload/image", files=files, headers=headers)
        self.assertEqual(response.status_code, 200)
        
        data = response.json()["data"]
        assets_dir = os.path.join(self.root_dir, "assets", "images")
        uploaded_file = os.path.join(assets_dir, data["filename"])
        
        with Image.open(uploaded_file) as saved_img:
            width, height = saved_img.size
            ratio = width / height
            target_ratio = 433.33 / 400
            self.assertAlmostEqual(ratio, target_ratio, places=2)
        
        os.remove(uploaded_file)

    def test_09_serve_icon(self):
        icons_dir = os.path.join(self.root_dir, "assets", "icons")
        os.makedirs(icons_dir, exist_ok=True)
        temp_icon = os.path.join(icons_dir, "test_temp_icon.svg")
        with open(temp_icon, "w") as f:
            f.write("<svg></svg>")
        
        try:
            response = requests.get(f"http://127.0.0.1:5001/assets/icons/test_temp_icon.svg")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.text, "<svg></svg>")
        finally:
            if os.path.exists(temp_icon):
                os.remove(temp_icon)

if __name__ == "__main__":
    unittest.main()
