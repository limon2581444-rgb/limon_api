import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import anthropic

app = Flask(__name__)
CORS(app)

# আপনার দেওয়া এপিআই কি এখানে সেট করা হলো
ANTHROPIC_API_KEY = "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"

@app.route("/", methods=["GET"])
def home():
    return jsonify({"status": "Trade Lens API is running successfully!"})

@app.route("/", methods=["POST"])
def analyze_chart():
    try:
        data = request.json
        image_data = data.get("image")
        message = data.get("message", "Analyze this candlestick chart and return BUY or SELL signal")

        if not image_data:
            return jsonify({"error": "No image provided"}), 400

        # বেস ৬৪ ইমেজ ডাটা থেকে হেডার অংশ বাদ দেওয়া (যদি থাকে)
        if "," in image_data:
            image_data = image_data.split(",")[1]

        # Anthropic क्लाइंट ইনিশিয়ালাইজ করা
        client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

        # Claude মডেলের মাধ্যমে চার্ট অ্যানালাইসিস রিকোয়েস্ট পাঠানো
        response = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=300,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": "image/png",
                                "data": image_data,
                            },
                        },
                        {
                            "type": "text", 
                            "text": message + " (Give a short prediction like BUY or SELL)"
                        }
                    ],
                }
            ],
        )

        prediction = response.content[0].text.strip()

        return jsonify({
            "prediction": prediction,
            "status": "success"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
