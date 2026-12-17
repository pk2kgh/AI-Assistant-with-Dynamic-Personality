from flask import Flask, request, jsonify, render_template
from model import generate_ai_response
from config import MODELS
import time

app = Flask(__name__)

TONE_PROMPTS = {
    "formal": "You are a professional AI assistant helping with customer inquiries. Provide a helpful and concise response.",
    "casual": "You are a casual and friendly AI assistant helping with customer inquiries. Provide a friendly response.",
    "cheerful": "You are a cheerful and funny AI assistant helping with customer inquiries. Provide a funny response.",
}

@app.route('/', methods=['GET'])
def index():
    return render_template('index.html', models=list(MODELS.keys()))

@app.route('/models', methods=['GET'])
def list_models():
    """Optional endpoint so your frontend can dynamically populate available models."""
    return jsonify({key: {"provider": cfg["provider"], "model_id": cfg["model_id"]} for key, cfg in MODELS.items()})

@app.route('/generate', methods=['POST'])
def generate():
    data = request.json
    user_message = data.get('message')
    model_key = data.get('model')
    tone = data.get('tone', 'formal')

    if not user_message or not model_key:
        return jsonify({"error": "Missing message or model selection"}), 400

    system_prompt = TONE_PROMPTS.get(tone)
    if not system_prompt:
        return jsonify({"error": "Invalid tone selection"}), 400

    if model_key not in MODELS:
        return jsonify({"error": f"Invalid model selection. Choose from: {list(MODELS.keys())}"}), 400

    start_time = time.time()

    try:
        result = generate_ai_response(model_key, system_prompt, user_message)
        result['duration'] = time.time() - start_time
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)