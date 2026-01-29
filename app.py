from flask import Flask, render_template, request, session, redirect, url_for
from datetime import date
import uuid

app = Flask(__name__)
app.secret_key = "loan_secret_key"

# ---------------- HELPERS ----------------

def calculate_age(dob):
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

def safe_int(value, default=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default

def calculate_emi(loan, years, rate=12):
    r = rate / (12 * 100)
    n = years * 12
    emi = (loan * r * (1 + r) ** n) / ((1 + r) ** n - 1)
    return round(emi, 2)

def emi_schedule(loan, years, rate=12):
    r = rate / (12 * 100)
    n = years * 12
    emi = calculate_emi(loan, years, rate)
    balance = loan
    schedule = []

    for m in range(1, n + 1):
        interest = round(balance * r, 2)
        principal = round(emi - interest, 2)
        balance = round(balance - principal, 2)

        schedule.append({
            "month": m,
            "emi": emi,
            "principal": principal,
            "interest": interest,
            "balance": max(balance, 0)
        })

    return schedule

# ---------------- ROUTES ----------------

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form.get("name")
        dob = date.fromisoformat(request.form.get("dob"))
        age = calculate_age(dob)

        income = safe_int(request.form.get("income"))
        other_income = safe_int(request.form.get("other_income"))
        total_income = income + other_income

        loan_amount = safe_int(request.form.get("loan_amount"))
        years = safe_int(request.form.get("loan_tenure"))

        existing_loan = request.form.get("existing_loan", "No")
        existing_emi = safe_int(request.form.get("existing_emi"))

        if age < 21 or age > 60:
            return render_template("result.html",
                                   status="Rejected",
                                   reason="Age must be between 21 and 60")

        if total_income < 15000:
            return render_template("result.html",
                                   status="Rejected",
                                   reason="Minimum income should be ₹15,000")

        emi = calculate_emi(loan_amount, years)

        if existing_loan == "Yes" and (existing_emi + emi) > total_income * 0.4:
            return render_template("result.html",
                                   status="Rejected",
                                   reason="EMI exceeds 40% of income",
                                   emi=emi)

        loan_id = str(uuid.uuid4())[:8]

        loan_data = {
            "id": loan_id,
            "name": name,
            "amount": loan_amount,
            "years": years,
            "emi": emi
        }

        session.setdefault("loans", [])
        session["loans"].append(loan_data)
        session.modified = True

        return render_template("result.html",
                               status="Approved",
                               name=name,
                               emi=emi)

    return render_template("index.html")

# ---------------- MY LOANS + DASHBOARD ----------------

@app.route("/loans")
def loans():
    loans = session.get("loans", [])

    total_loan_amount = sum(l["amount"] for l in loans)
    total_emi = sum(l["emi"] for l in loans)

    # --- Loan limit logic ---
    estimated_income = total_emi * 3 if total_emi else 0
    loan_limit = estimated_income * 20
    remaining_limit = max(loan_limit - total_loan_amount, 0)

    return render_template(
        "loans.html",
        loans=loans,
        total_loan_amount=total_loan_amount,
        loan_limit=loan_limit,
        remaining_limit=remaining_limit
    )

# ---------------- LOAN DETAILS ----------------

@app.route("/loan/<loan_id>")
def loan_detail(loan_id):
    loans = session.get("loans", [])
    loan = next((l for l in loans if l["id"] == loan_id), None)

    if not loan:
        return redirect(url_for("loans"))

    schedule = emi_schedule(loan["amount"], loan["years"])
    return render_template("loan_detail.html", loan=loan, schedule=schedule)

# ---------------- RUN ----------------

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
