from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

from skinsense_graph import run_SkinSense


load_dotenv()

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}

    user_message = data.get("message", "").strip()
    skin_type = data.get("skin_type", "")
    concern = data.get("concern", "")
    budget = data.get("budget", "")

    if not user_message:
        return jsonify({
            "reply": "Silakan tulis pertanyaan skincare kamu dulu ya."
        }), 400

    try:
        answer = run_SkinSense(
            user_message=user_message,
            skin_type=skin_type,
            concern=concern,
            budget=budget
        )

        return jsonify({"reply": answer})

    except Exception as e:
        return jsonify({
            "reply": f"Terjadi error pada server: {str(e)}"
        }), 500
    
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)