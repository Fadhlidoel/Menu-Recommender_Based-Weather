import os
import json
import uuid
from functools import wraps
from flask import Flask, request, jsonify, send_from_directory, render_template
from flask_cors import CORS
from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, '..', 'assets', 'images')
FONTS_DIR = os.path.join(BASE_DIR, '..', 'assets', 'fonts')
ICONS_DIR = os.path.join(BASE_DIR, '..', 'assets', 'icons')

app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app)

CONFIG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'config')
MENU_CONFIG_PATH = os.path.join(CONFIG_DIR, 'menu_config.json')
ADMIN_PASSWORD = "1506"

def load_menu_config():
    with open(MENU_CONFIG_PATH, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_menu_config(config):
    with open(MENU_CONFIG_PATH, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)

def require_password(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Unauthorized', 'message': 'Password required'}), 401
        password = auth_header.split(' ')[1]
        if password != ADMIN_PASSWORD:
            return jsonify({'error': 'Unauthorized', 'message': 'Invalid password'}), 401
        return f(*args, **kwargs)
    return decorated

@app.route('/api/auth/verify', methods=['POST'])
def verify_password():
    data = request.get_json()
    password = data.get('password') if data else None
    if password == ADMIN_PASSWORD:
        return jsonify({'success': True, 'message': 'Password verified'}), 200
    return jsonify({'success': False, 'message': 'Invalid password'}), 401

@app.route('/api/menu', methods=['GET'])
@require_password
def get_menu():
    config = load_menu_config()
    return jsonify({'success': True, 'data': config.get('coffees', {})}), 200

@app.route('/api/menu/<coffee_id>', methods=['GET'])
@require_password
def get_menu_item(coffee_id):
    config = load_menu_config()
    coffee = config.get('coffees', {}).get(coffee_id)
    if not coffee:
        return jsonify({'success': False, 'message': 'Menu item not found'}), 404
    return jsonify({'success': True, 'data': coffee}), 200

@app.route('/api/menu', methods=['POST'])
@require_password
def create_menu_item():
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No data provided'}), 400
    
    required_fields = ['id', 'name', 'description', 'temp_type', 'image', 'rating', 'category']
    for field in required_fields:
        if field not in data:
            return jsonify({'success': False, 'message': f'Missing field: {field}'}), 400
    
    config = load_menu_config()
    if data['id'] in config.get('coffees', {}):
        return jsonify({'success': False, 'message': 'Menu item already exists'}), 409
    
    config['coffees'][data['id']] = {
        'name': data['name'],
        'description': data['description'],
        'temp_type': data['temp_type'],
        'image': data['image'],
        'rating': data['rating'],
        'category': data['category']
    }
    save_menu_config(config)
    return jsonify({'success': True, 'data': config['coffees'][data['id']]}), 201

@app.route('/api/menu/<coffee_id>', methods=['PUT'])
@require_password
def update_menu_item(coffee_id):
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No data provided'}), 400
    
    config = load_menu_config()
    if coffee_id not in config.get('coffees', {}):
        return jsonify({'success': False, 'message': 'Menu item not found'}), 404
    
    allowed_fields = ['name', 'description', 'temp_type', 'image', 'rating', 'category']
    for field in allowed_fields:
        if field in data:
            config['coffees'][coffee_id][field] = data[field]
    
    save_menu_config(config)
    return jsonify({'success': True, 'data': config['coffees'][coffee_id]}), 200

@app.route('/api/menu/<coffee_id>', methods=['DELETE'])
@require_password
def delete_menu_item(coffee_id):
    config = load_menu_config()
    if coffee_id not in config.get('coffees', {}):
        return jsonify({'success': False, 'message': 'Menu item not found'}), 404
    
    del config['coffees'][coffee_id]
    save_menu_config(config)
    return jsonify({'success': True, 'message': 'Menu item deleted'}), 200

@app.route('/api/weather-config', methods=['GET'])
@require_password
def get_weather_config():
    config = load_menu_config()
    return jsonify({'success': True, 'data': config.get('weather_rules', {})}), 200

@app.route('/api/weather-config', methods=['PUT'])
@require_password
def update_weather_config():
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No data provided'}), 400
    
    config = load_menu_config()
    config['weather_rules'] = data
    save_menu_config(config)
    return jsonify({'success': True, 'data': config['weather_rules']}), 200

@app.route('/api/weather-config/<rule_key>', methods=['GET'])
@require_password
def get_weather_rule(rule_key):
    config = load_menu_config()
    rule = config.get('weather_rules', {}).get(rule_key)
    if not rule:
        return jsonify({'success': False, 'message': 'Weather rule not found'}), 404
    return jsonify({'success': True, 'data': rule}), 200

@app.route('/api/weather-config/<rule_key>', methods=['PUT'])
@require_password
def update_weather_rule(rule_key):
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'message': 'No data provided'}), 400
    
    config = load_menu_config()
    config['weather_rules'][rule_key] = data
    save_menu_config(config)
    return jsonify({'success': True, 'data': config['weather_rules'][rule_key]}), 200

@app.route('/api/weather-config/<rule_key>', methods=['DELETE'])
@require_password
def delete_weather_rule(rule_key):
    config = load_menu_config()
    if rule_key not in config.get('weather_rules', {}):
        return jsonify({'success': False, 'message': 'Weather rule not found'}), 404
    
    del config['weather_rules'][rule_key]
    save_menu_config(config)
    return jsonify({'success': True, 'message': 'Weather rule deleted'}), 200

@app.route('/api/upload/image', methods=['POST'])
@require_password
def upload_image():
    if 'file' not in request.files:
        return jsonify({'success': False, 'message': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'success': False, 'message': 'No file selected'}), 400
    
    allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    ext = file.filename.rsplit('.', 1)[-1].lower() if '.' in file.filename else ''
    if ext not in allowed_extensions:
        return jsonify({'success': False, 'message': 'Invalid file type'}), 400
    
    os.makedirs(ASSETS_DIR, exist_ok=True)
    
    unique_filename = f"{uuid.uuid4().hex}.{ext}"
    filepath = os.path.join(ASSETS_DIR, unique_filename)
    file.save(filepath)
    
    target_ratio = 433.33 / 400
    try:
        with Image.open(filepath) as img:
            width, height = img.size
            current_ratio = width / height
            
            if abs(current_ratio - target_ratio) > 0.01:
                if current_ratio > target_ratio:
                    new_width = int(height * target_ratio)
                    left = (width - new_width) // 2
                    img = img.crop((left, 0, left + new_width, height))
                else:
                    new_height = int(width / target_ratio)
                    top = (height - new_height) // 2
                    img = img.crop((0, top, width, top + new_height))
                
                img.save(filepath)
            
            return jsonify({
                'success': True,
                'data': {
                    'filename': unique_filename,
                    'path': f'/assets/images/{unique_filename}',
                    'url': f'/assets/images/{unique_filename}'
                }
            }), 200
    except Exception as e:
        if os.path.exists(filepath):
            os.remove(filepath)
        return jsonify({'success': False, 'message': f'Image processing failed: {str(e)}'}), 500

@app.route('/assets/images/<path:filename>', methods=['GET'])
def serve_image(filename):
    return send_from_directory(ASSETS_DIR, filename)

@app.route('/assets/fonts/<path:filename>', methods=['GET'])
def serve_font(filename):
    return send_from_directory(FONTS_DIR, filename)

@app.route('/assets/icons/<path:filename>', methods=['GET'])
def serve_icon(filename):
    return send_from_directory(ICONS_DIR, filename)

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'ok', 'service': 'admin-api'}), 200

@app.route('/', methods=['GET'])
def admin_dashboard():
    return render_template('index.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)