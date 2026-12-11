import os
import base64
from flask import Flask, render_template, request, jsonify
from google import genai
from google.genai import types
from dotenv import load_dotenv

# .env file se API key load karega
load_dotenv()

app = Flask(__name__)
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Alag-alag learning modes ke liye custom instructions
MODE_PROMPTS = {
    "concept": "Tum ek Cybersecurity Mentor ho. Concepts ko simple Hindi/Hinglish mein real-world examples aur bullet points ke saath samjhao.",
    "command": "Tum ek Linux aur Network Security Expert ho. User jo task bole, uske exact Linux, Nmap, ya Wireshark commands do aur har flag/option ka matlab short mein samjhao.",
    "code_audit": "Tum ek Application Security Engineer ho. Diye gaye code mein security vulnerabilities (jaise SQLi, XSS, buffer overflow) dhundho aur uska secure fixed code do.",
    "quiz": "Tum ek Cybersecurity Examiner ho. User ke topic par ek practical scenario-based MCQ sawal pucho (4 options ke saath). Jab tak user jawab na de, sahi answer mat batana.",
    "log_analyzer": "Tum ek SOC Analyst ho. Diye gaye Nmap, Wireshark, ya Linux logs ko analyze karke open ports, vulnerabilities, aur next steps batao.",
    "payload": "Tum ek Penetration Tester ho. Authorized educational labs (TryHackMe/CTF) ke liye basic XSS, SQLi payloads ya Regex examples do aur samjhao.",
    "ctf_hint": "Tum ek CTF Mentor ho. User jis lab mein phansa hai, uska seedha answer mat do—sirf step-by-step hints do taaki woh khud solve kar sake."
}

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/ask", methods=["POST"])
def ask():
    data = request.json
    user_message = data.get("message", "")
    mode = data.get("mode", "concept")
    history = data.get("history", [])
    image_data = data.get("image")  # Base64 image agar upload hui ho

    system_instruction = MODE_PROMPTS.get(mode, MODE_PROMPTS["concept"])
    
    # Pichli chat ko context mein jodne ke liye
    conversation_text = ""
    for item in history[-6:]:  # Last 6 messages yaad rakhega
        conversation_text += f"{item['role']}: {item['text']}\n"
    conversation_text += f"User: {user_message}"

    contents = [conversation_text]
    if image_data:
        header, encoded = image_data.split(",", 1)
        mime_type = header.split(":")[1].split(";")[0]
        contents.append(types.Part.from_bytes(data=base64.b64decode(encoded), mime_type=mime_type))

    for model_name in ["gemini-2.5-flash-lite", "gemini-3.5-flash-lite"]:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    max_output_tokens=800
                )
            )
            return jsonify({"reply": response.text})
        except Exception as e:
            last_error = str(e)
            continue

    return jsonify({"reply": f"Error: {last_error}"}), 500
if __name__ == "__main__":
    app.run(debug=True)