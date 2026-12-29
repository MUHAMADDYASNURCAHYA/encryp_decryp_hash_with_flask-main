from flask import Flask, render_template, request, jsonify, send_file
import json
import string
import random
import hashlib
from io import BytesIO

app = Flask(__name__)

ALPHABET_LOWER = list(string.ascii_lowercase)
ALPHABET_UPPER = list(string.ascii_uppercase)

# Maximum input length to prevent memory issues
MAX_TEXT_LENGTH = 1000000

# Available hash algorithms
HASH_ALGORITHMS = {
    'md5': hashlib.md5,
    'sha1': hashlib.sha1,
    'sha224': hashlib.sha224,
    'sha256': hashlib.sha256,
    'sha384': hashlib.sha384,
    'sha512': hashlib.sha512,
    'blake2b': hashlib.blake2b,
    'blake2s': hashlib.blake2s,
    'sha3_224': hashlib.sha3_224,
    'sha3_256': hashlib.sha3_256,
    'sha3_384': hashlib.sha3_384,
    'sha3_512': hashlib.sha3_512,
}

def generate_key():
    shuffled = ALPHABET_LOWER.copy()
    random.shuffle(shuffled)
    key = {a: b for a, b in zip(ALPHABET_LOWER, shuffled)}
    # uppercase mapping
    key.update({a.upper(): b.upper() for a, b in key.items()})
    return key

def encrypt_text(text, key):
    return ''.join(key.get(ch, ch) for ch in text)

def invert_key(key):
    return {v: k for k, v in key.items()}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate_key', methods=['POST'])
def api_generate_key():
    key = generate_key()
    return jsonify(key)

@app.route('/encrypt', methods=['POST'])
def api_encrypt():
    data = request.json or {}
    text = data.get('text', '')
    key = data.get('key')
    
    if not key:
        return jsonify({'error': 'Key missing'}), 400
    
    if len(text) > MAX_TEXT_LENGTH:
        return jsonify({'error': f'Text too long (max {MAX_TEXT_LENGTH} characters)'}), 400

    try:
        result = encrypt_text(text, key)
    except Exception as e:
        return jsonify({'error': str(e)}), 400

    return jsonify({'output': result})

@app.route('/decrypt', methods=['POST'])
def api_decrypt():
    data = request.json or {}
    text = data.get('text', '')
    key = data.get('key')
    
    if not key:
        return jsonify({'error': 'Key missing'}), 400
    
    if len(text) > MAX_TEXT_LENGTH:
        return jsonify({'error': f'Text too long (max {MAX_TEXT_LENGTH} characters)'}), 400

    inv = invert_key(key)
    try:
        result = encrypt_text(text, inv)
    except Exception as e:
        return jsonify({'error': str(e)}), 400

    return jsonify({'output': result})

@app.route('/export_key', methods=['POST'])
def api_export_key():
    data = request.json or {}
    key = data.get('key')
    if not key:
        return jsonify({'error': 'Key missing'}), 400

    content = json.dumps(key, indent=2)
    b = BytesIO()
    b.write(content.encode('utf-8'))
    b.seek(0)

    return send_file(
        b,
        mimetype='application/json',
        as_attachment=True,
        download_name='substitution_key.json'
    )

@app.route('/hash', methods=['POST'])
def api_hash():
    """
    Hash text using various algorithms.
    Request body: {
        "text": "string to hash",
        "method": "sha256" (default)
    }
    """
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    text = data.get("text", "")
    method = data.get("method", "sha256").lower()
    
    # Validate input
    if not text:
        return jsonify({"error": "Text cannot be empty"}), 400
    
    if len(text) > MAX_TEXT_LENGTH:
        return jsonify({"error": f"Text too long (max {MAX_TEXT_LENGTH} characters)"}), 400
    
    # Check if method is supported
    if method not in HASH_ALGORITHMS:
        available = ", ".join(sorted(HASH_ALGORITHMS.keys()))
        return jsonify({
            "error": f"Hash method '{method}' not supported",
            "available_methods": sorted(HASH_ALGORITHMS.keys())
        }), 400

    try:
        # Get the hash function and compute hash
        hash_func = HASH_ALGORITHMS[method]
        hashed = hash_func(text.encode('utf-8')).hexdigest()
        
        return jsonify({
            "output": hashed,
            "method": method,
            "length": len(hashed)
        })

    except Exception as e:
        return jsonify({"error": f"Hashing failed: {str(e)}"}), 500

@app.route('/hash/available', methods=['GET'])
def api_hash_available():
    """
    Get list of available hash algorithms.
    """
    algorithms = []
    for name, func in HASH_ALGORITHMS.items():
        # Get digest size for each algorithm
        try:
            digest_size = func().digest_size
            hex_length = digest_size * 2
            algorithms.append({
                "name": name,
                "digest_size_bytes": digest_size,
                "hex_length": hex_length
            })
        except:
            algorithms.append({
                "name": name,
                "digest_size_bytes": "variable",
                "hex_length": "variable"
            })
    
    return jsonify({
        "algorithms": algorithms,
        "count": len(algorithms)
    })

@app.route('/hash/compare', methods=['POST'])
def api_hash_compare():
    """
    Hash text with multiple algorithms at once.
    Request body: {
        "text": "string to hash",
        "methods": ["sha256", "md5", "sha512"] (optional, defaults to all)
    }
    """
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    text = data.get("text", "")
    methods = data.get("methods", list(HASH_ALGORITHMS.keys()))
    
    if not text:
        return jsonify({"error": "Text cannot be empty"}), 400
    
    if len(text) > MAX_TEXT_LENGTH:
        return jsonify({"error": f"Text too long (max {MAX_TEXT_LENGTH} characters)"}), 400
    
    # Validate all methods
    invalid_methods = [m for m in methods if m.lower() not in HASH_ALGORITHMS]
    if invalid_methods:
        return jsonify({
            "error": f"Invalid methods: {', '.join(invalid_methods)}",
            "available_methods": sorted(HASH_ALGORITHMS.keys())
        }), 400
    
    try:
        results = {}
        for method in methods:
            method_lower = method.lower()
            hash_func = HASH_ALGORITHMS[method_lower]
            hashed = hash_func(text.encode('utf-8')).hexdigest()
            results[method_lower] = {
                "hash": hashed,
                "length": len(hashed)
            }
        
        return jsonify({
            "text_length": len(text),
            "results": results
        })
    
    except Exception as e:
        return jsonify({"error": f"Hashing failed: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(debug=True)