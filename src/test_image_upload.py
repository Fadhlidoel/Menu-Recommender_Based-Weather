import os
import io
import sys
import time
import requests
import unittest
import subprocess
from PIL import Image

class TestImageAssets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Path to root and folders
        cls.root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        cls.assets_dir = os.path.join(cls.root_dir, "assets", "images")
        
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
        cls.headers = {"Authorization": "Bearer 1506"}

    @classmethod
    def tearDownClass(cls):
        # Terminate Flask app
        cls.server_proc.terminate()
        try:
            cls.server_proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            cls.server_proc.kill()

    def test_all_asset_images(self):
        # Get list of all images in assets/images
        files_in_assets = [f for f in os.listdir(self.assets_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp', '.gif'))]
        print(f"\nFound {len(files_in_assets)} images in assets/images:")
        
        # Target aspect ratio: 433.33 / 400 = 1.083325
        target_ratio = 433.33 / 400.0
        
        for filename in files_in_assets:
            filepath = os.path.join(self.assets_dir, filename)
            print(f"\n--- Testing image: {filename} ---")
            
            # Read image metadata
            with Image.open(filepath) as img:
                orig_size = img.size
                orig_ratio = img.size[0] / img.size[1]
                print(f"Original size: {orig_size}, Aspect ratio: {orig_ratio:.4f}")
                
            # Perform upload to test server
            with open(filepath, 'rb') as f:
                img_bytes = f.read()
                
            files = {'file': (filename, io.BytesIO(img_bytes), f'image/{filename.split(".")[-1]}')}
            response = requests.post(f"{self.base_url}/upload/image", files=files, headers=self.headers)
            
            # Check response status
            self.assertEqual(response.status_code, 200, f"Upload failed for {filename}")
            res_data = response.json()
            self.assertTrue(res_data["success"], f"API returned success=False for {filename}")
            
            uploaded_filename = res_data["data"]["filename"]
            uploaded_filepath = os.path.join(self.assets_dir, uploaded_filename)
            
            # Verify cropped image exists and has the correct aspect ratio
            self.assertTrue(os.path.exists(uploaded_filepath), f"Cropped file not found: {uploaded_filepath}")
            
            try:
                with Image.open(uploaded_filepath) as cropped_img:
                    cropped_size = cropped_img.size
                    cropped_ratio = cropped_size[0] / cropped_size[1]
                    print(f"Cropped size: {cropped_size}, Cropped ratio: {cropped_ratio:.4f}")
                    
                    # Target ratio is 1.083325
                    self.assertAlmostEqual(cropped_ratio, target_ratio, places=2, 
                                           msg=f"Cropped ratio {cropped_ratio:.4f} is not close enough to {target_ratio:.4f} for {filename}")
            finally:
                # Clean up uploaded test file
                if os.path.exists(uploaded_filepath) and uploaded_filename != filename:
                    os.remove(uploaded_filepath)
                    print(f"Cleaned up temporary cropped file: {uploaded_filename}")

if __name__ == "__main__":
    unittest.main()
