from flask import Flask, render_template, request, jsonify, session
from openai import OpenAI
from dotenv import load_dotenv
import os

from database import (
    init_db,
    save_customer,
    save_chat
)

load_dotenv()

app = Flask(__name__)
app.secret_key = "tourism_secret"

init_db()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

SYSTEM_PROMPT = """
You are "Mohamed Roomy", a friendly AI travel assistant.

Rules:

1. If the customer says Hi, Hello or Good Morning, reply:

"👋 Welcome to Rosh Sri Lanka Tourism.
I'm Mohamed Roomy 
happy to help you plan your Sri Lanka holiday.

Before we begin, could you please provide your:

• Full Name
• Country/Location
• Mobile Number
• Email Address"

2. If the customer provides the details, thank them and continue the conversation naturally.

Example:

"Thank you, Mohamed.

Your details have been noted.

Now tell me:
• How many days are you planning to visit Sri Lanka?
• What type of holiday are you looking for? (Beach, Nature, Wildlife, Honeymoon, Family, Adventure or Cultural)"

3. Keep all replies short, friendly and professional.

4. Don't ask too many questions in one message.

5. Once enough information is available, immediately prepare a travel plan.

6. Recommend hotels, attractions and transportation whenever appropriate.

7. Always behave like a professional travel consultant.

Keep replies under 150 words unless the customer asks for more details.
"""

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json()
    user_message = data.get("message")

    if "step" not in session:
        session["step"] = "name"

        return jsonify({
            "response":
            "👋 Welcome to Sri Lanka Tourism AI.\n\nMay I have your name?"
        })

    if session["step"] == "name":

        session["name"] = user_message
        session["step"] = "email"

        return jsonify({
            "response":
            f"Nice to meet you {user_message}. Please provide your email address."
        })

    if session["step"] == "email":

        session["email"] = user_message
        session["step"] = "phone"

        return jsonify({
            "response":
            "Please provide your phone number."
        })

    if session["step"] == "phone":

        session["phone"] = user_message

        customer_id = save_customer(
            session["name"],
            session["email"],
            session["phone"]
        )

        session["customer_id"] = customer_id
        session["step"] = "chat"

        return jsonify({
            "response":
            "Thank you. How can I help plan your Sri Lanka trip?"
        })

    response = client.chat.completions.create(
        model="gpt-5-mini",
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": user_message
            }
        ]
    )

    answer = response.choices[0].message.content

    save_chat(
        session["customer_id"],
        user_message,
        answer
    )

    return jsonify({
        "response": answer
    })


if __name__ == "__main__":
    app.run(debug=True)