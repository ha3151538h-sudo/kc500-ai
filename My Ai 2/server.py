import os
from flask import Flask, request, jsonify, send_file
from google import genai

app = Flask(__name__)

# يقرأ المفتاح بأمان من إعدادات السيرفر السحابي
api_key = os.environ.get("AQ.Ab8RN6LpR_zuAGqkcJ4evVCRgI8DIezIKqfBUqPohcQVhddwCw")
client = genai.Client(api_key="AQ.Ab8RN6LpR_zuAGqkcJ4evVCRgI8DIezIKqfBUqPohcQVhddwCw")

@app.route('/')
def home():
    return send_file('index.html')

@app.route('/ask', methods=['POST'])
def ask():
    data = request.json
    user_message = data.get('message', '')
    history = data.get('history', [])

    context_text = ""
    for item in history[-6:]:
        role = "User" if item['sender'] == 'user' else "Assistant"
        context_text += f"{role}: {item['text']}\n"

    system_instruction = """You are an advanced, intelligent AI assistant.
    Capabilities:
    1. Programming: Write clean, working code with clear explanations when asked.
    2. Mathematics: Solve complex math problems step-by-step clearly.
    3. Languages: When explaining foreign words or phrases (like French, English, etc.), ALWAYS provide the Arabic meaning AND write the phonetic pronunciation in Arabic letters (e.g., Bonjour -> المعنى: صباح الخير | النطق: بونجور).
    4. Natural & Clear: Reply in the user's language (Arabic or English). Do NOT use riddles or binary puzzles.
    
    Emotion Tag Rule:
    At the VERY BEGINNING of your response, put ONE tag inside brackets:
    [NEUTRAL], [HAPPY], [SAD], [ANGRY], or [PLEADING]"""

    full_prompt = f"{system_instruction}\n\nConversation History:\n{context_text}\nUser: {user_message}\nAssistant:"

    try:
        response = client.models.generate_content(
            model='gemini-3.5-flash-lite',
            contents=full_prompt,
        )
        raw_text = response.text.strip()
        emotion = "NEUTRAL"
        reply_text = raw_text

        for tag in ["[NEUTRAL]", "[HAPPY]", "[SAD]", "[ANGRY]", "[PLEADING]"]:
            if raw_text.startswith(tag):
                emotion = tag.replace("[", "").replace("]", "")
                reply_text = raw_text.replace(tag, "").strip()
                break

        return jsonify({'reply': reply_text, 'emotion': emotion})
    except Exception as e:
        print("API Error:", e)
        if "429" in str(e) or "Quota" in str(e):
            return jsonify({'reply': 'لقد أرسلت رسائل سريعة جداً، انتظر 15 ثانية ثم حاول مجدداً.', 'emotion': 'SAD'}), 429
        return jsonify({'reply': 'SYSTEM ERROR. CHECK SERVER LOGS.', 'emotion': 'SAD'}), 500

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
