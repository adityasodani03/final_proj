from flask import Flask, request, jsonify, render_template
import json
import os
import re

app = Flask(__name__)

DATA_FILE = "numbers.json"
ENV_FILE = ".env"
ENV_KEY = "MY_PHONE_NUMBER"


def load_numbers():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_numbers(numbers):
    with open(DATA_FILE, "w") as f:
        json.dump(numbers, f, indent=2)


def update_env(numbers):
    value = ",".join(numbers)
    lines = []

    if os.path.exists(ENV_FILE):
        with open(ENV_FILE, "r") as f:
            lines = f.readlines()

    updated = False
    for i, line in enumerate(lines):
        if line.startswith(f"{ENV_KEY}="):
            lines[i] = f"{ENV_KEY}={value}\n"
            updated = True
            break

    if not updated:
        lines.append(f"{ENV_KEY}={value}\n")

    with open(ENV_FILE, "w") as f:
        f.writelines(lines)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/save-number", methods=["POST"])
def save_number():
    data = request.json
    number = data.get("number", "").strip()

    if not re.match(r"^\+?\d{10,15}$", number):
        return jsonify({"error": "Invalid phone number"}), 400

    if not number.startswith("+"):
        number = "+" + number

    numbers = load_numbers()

    if number not in numbers:
        numbers.append(number)
        save_numbers(numbers)
        update_env(numbers)   # 🔹 update .env here

    return jsonify({
        "status": "success",
        "numbers": numbers
    })


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)

