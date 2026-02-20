from flask import Flask, request, jsonify
import csv
import os
from datetime import datetime

app = Flask(__name__)

USER_FILE = "users.csv"
TRANSACTION_FILE = "transactions.csv"


# ==============================
# LOAD USERS
# ==============================
def load_users():
    users = []

    if not os.path.exists(USER_FILE):
        print("users.csv NOT FOUND")
        return users

    with open(USER_FILE, mode='r', newline='', encoding='utf-8') as file:
        reader = csv.DictReader(file)

        print("CSV HEADERS:", reader.fieldnames)

        for row in reader:
            print("LOADED ROW:", row)
            users.append(row)

    return users


# ==============================
# SAVE USERS
# ==============================
def save_users(users):
    if not users:
        return

    fieldnames = users[0].keys()

    with open(USER_FILE, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(users)



# ==============================
# SAVE TRANSACTION
# ==============================
def save_transaction(account_no, type, amount):
    file_exists = os.path.isfile(TRANSACTION_FILE)

    with open(TRANSACTION_FILE, mode='a', newline='', encoding='utf-8') as file:
        fieldnames = ["account_no", "type", "amount", "date"]
        writer = csv.DictWriter(file, fieldnames=fieldnames)

        if not file_exists:
            writer.writeheader()

        writer.writerow({
            "account_no": account_no,
            "type": type,
            "amount": amount,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })


@app.route("/")
def home():
    return "ATM Backend Running Successfully!"


# ==============================
# LOGIN
# ==============================
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    account_no = data.get("account_no", "").strip()
    pin = data.get("pin", "").strip()

    users = load_users()

    for user in users:
        if user["account_no"].strip() == account_no:
            if user["pin"].strip() == pin:
                return jsonify({
                    "status": "success",
                    "balance": user["balance"]
                })
            else:
                return jsonify({"status": "failed"})

    return jsonify({"status": "failed"})

# ==============================
# BALANCE
# ==============================
@app.route("/balance", methods=["POST"])
def balance():
    data = request.json

    account_no = str(data.get("account_no", "")).strip()
    print("BALANCE REQUEST:", account_no)

    users = load_users()

    for user in users:
        if user.get("account_no", "").strip() == account_no:
            print("ACCOUNT FOUND, BALANCE:", user.get("balance"))
            return jsonify({"balance": user.get("balance", "0")})

    print("NO ACCOUNT MATCHED")
    return jsonify({"balance": "0"})


# ==============================
# DEPOSIT
# ==============================
@app.route("/deposit", methods=["POST"])
def deposit():
    data = request.json
    account_no = data["account_no"].strip()
    amount = int(data["amount"])

    if amount <= 0:
        return jsonify({"status": "invalid_amount"})

    users = load_users()

    for user in users:
        if user["account_no"].strip() == account_no:
            new_balance = int(user["balance"]) + amount
            user["balance"] = str(new_balance)

            save_users(users)
            save_transaction(account_no, "Deposit", amount)

            return jsonify({
                "status": "success",
                "balance": new_balance
            })

    return jsonify({"status": "failed"})
# ==============================
# WITHDRAW
# ==============================
@app.route("/withdraw", methods=["POST"])
def withdraw():
    data = request.json
    account_no = data["account_no"].strip()
    amount = int(data["amount"])

    if amount <= 0:
        return jsonify({"status": "invalid_amount"})

    users = load_users()

    for user in users:
        if user["account_no"].strip() == account_no:

            current_balance = int(user["balance"])

            if amount > current_balance:
                return jsonify({"status": "insufficient"})

            new_balance = current_balance - amount
            user["balance"] = str(new_balance)

            save_users(users)
            save_transaction(account_no, "Withdraw", amount)

            return jsonify({
                "status": "success",
                "balance": new_balance
            })

    return jsonify({"status": "failed"})
# ==============================
# TRANSACTIONS
# ==============================
@app.route("/transactions", methods=["POST"])
def transactions():
    data = request.json
    account_no = str(data.get("account_no", "")).strip()

    result = []

    if os.path.exists(TRANSACTION_FILE):
        with open(TRANSACTION_FILE, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row.get("account_no", "").strip() == account_no:
                    result.append(row)

    print("TRANSACTIONS FOUND:", len(result))
    return jsonify(result)


# ==============================
@app.route("/change_pin", methods=["POST"])
def change_pin():
    data = request.json
    account_no = data["account_no"].strip()
    old_pin = data["old_pin"].strip()
    new_pin = data["new_pin"].strip()

    users = load_users()

    for user in users:
        if user["account_no"].strip() == account_no:

            if user["pin"].strip() != old_pin:
                return jsonify({"status": "wrong_old_pin"})

            if len(new_pin) != 4 or not new_pin.isdigit():
                return jsonify({"status": "invalid_pin"})

            user["pin"] = new_pin
            save_users(users)

            return jsonify({"status": "success"})

    return jsonify({"status": "failed"})

# RUN SERVER
# ==============================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)


