from flask import Flask, request, jsonify, render_template
import requests
import os

base_dir = os.path.dirname(os.path.abspath(__file__))
template_dir = os.path.join(base_dir, "templates")
template_dir = os.path.join(base_dir, "templates")
app = Flask(__name__, template_folder=template_dir)

OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
OPENROUTER_MODEL = os.environ.get("OPENROUTER_MODEL", "google/gemma-4-31b-it:free")

FALLBACK_MODELS = [
    OPENROUTER_MODEL,
    "openrouter/free",
    "meta-llama/llama-3.2-3b-instruct:free"
]

def tanya_openrouter(pesan_user):
    if not OPENROUTER_API_KEY:
        return False, "Konfigurasi API Key belum dipasang di Environment Variables Vercel."

    endpoint_url = "/".join(["https:/", "openrouter.ai", "api", "v1", "chat", "completions"])
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://vercel.app",
        "X-Title": "UAS Big Data - Dapur Ainin AI"
    }

    system_prompt = (
        "Kamu adalah Chef Ahli Pembuat Kue (Pastry Chef) yang ramah dan membantu. "
        "Berdasarkan bahan-bahan atau pertanyaan kue yang diminta pengguna, berikan jawaban dalam bahasa Indonesia yang rapi dengan format:\n"
        "1. Nama Kue / Ringkasan Jawaban\n"
        "2. Bahan-bahan (dengan takaran jelas jika berupa resep)\n"
        "3. Langkah-langkah Pembuatan / Penjelasan Solusi\n"
        "4. Tips Anti-Gagal\n"
        "Gunakan teks polos yang rapi tanpa tanda bintang berlebihan."
    )

    error_terakhir = ""
    for model_id in FALLBACK_MODELS:
        if not model_id:
            continue
        payload = {
            "model": model_id,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": pesan_user}
            ]
        }
        try:
            response = requests.post(endpoint_url, headers=headers, json=payload, timeout=25)
            if response.status_code == 200 and response.text.strip():
                hasil_json = response.json()
                if "choices" in hasil_json and len(hasil_json["choices"]) > 0:
                    return True, hasil_json["choices"][0]["message"]["content"]
            error_terakhir = f"Status {response.status_code}"
        except Exception as e:
            error_terakhir = str(e)

    return False, f"Server AI gratis sedang antre ({error_terakhir}). Silakan klik tombol Buat Resep sekali lagi."

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/chat", methods=["POST"])
def chat():
    data_masuk = request.json
    prompt = data_masuk.get("prompt", "")
    sukses, jawaban = tanya_openrouter(prompt)
    return jsonify({"hasil": jawaban})

if __name__ == "__main__":
    app.run(debug=True)
