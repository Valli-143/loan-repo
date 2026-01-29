let step = 0;
const steps = document.querySelectorAll(".step");
const progress = document.getElementById("progress-bar");
const progressContainer = document.getElementById("progressContainer");

/* STEP NAVIGATION */
function nextStep() {
    if (!validateStep()) return;

    steps[step].classList.remove("active");
    step++;
    steps[step].classList.add("active");

    progress.style.width = ((step + 1) / steps.length) * 100 + "%";

    progressContainer.classList.remove("pulse");
    void progressContainer.offsetWidth;
    progressContainer.classList.add("pulse");
}

/* VALIDATION */
function validateStep() {
    let valid = true;
    steps[step].querySelectorAll("input, select, textarea").forEach(el => {
        if (!el.checkValidity()) {
            el.classList.add("shake");
            setTimeout(() => el.classList.remove("shake"), 400);
            valid = false;
        }
    });
    return valid;
}

/* EMI CALCULATION */
function updateEMI() {
    const loanAmount = document.getElementById("loanAmount");
    const yearsInput = document.getElementById("years");
    const incomeInput = document.querySelector("input[name='income']");

    if (!loanAmount || !yearsInput) return;

    const loan = parseInt(loanAmount.value || 0);
    const years = parseInt(yearsInput.value || 1);
    const income = incomeInput ? parseInt(incomeInput.value || 0) : 0;

    document.getElementById("loanValue").innerText = loan;
    document.getElementById("yearValue").innerText = years;

    const r = 12 / (12 * 100);
    const n = years * 12;

    let emi = (loan * r * Math.pow(1 + r, n)) /
              (Math.pow(1 + r, n) - 1);

    emi = Math.round(emi);
    document.getElementById("emi").innerText = emi;

    const ratio = income ? emi / income : 0;
    const emiBox = document.getElementById("emiBox");
    const emiStatus = document.getElementById("emiStatus");

    if (ratio < 0.3) {
        emiBox.className = "emi-box good";
        emiStatus.innerText = "✔ EMI is affordable";
        healthStatus.innerText = "Excellent";
        stressStatus.innerText = "Comfortable";
    } else if (ratio <= 0.4) {
        emiBox.className = "emi-box bad";
        emiStatus.innerText = "⚠ EMI manageable";
        healthStatus.innerText = "Good";
        stressStatus.innerText = "Manageable";
    } else {
        emiBox.className = "emi-box bad";
        emiStatus.innerText = "❌ EMI risky";
        healthStatus.innerText = "Risky";
        stressStatus.innerText = "High Risk";
    }
}

/* EXISTING EMI TOGGLE */
function toggleEMI(value) {
    const emi = document.getElementById("existingEmi");
    if (value === "Yes") {
        emi.style.display = "block";
        emi.required = true;
        emi.value = "";
    } else {
        emi.style.display = "none";
        emi.required = false;
        emi.value = 0;
    }
}

/* INPUT GLOW */
document.querySelectorAll("input, select, textarea").forEach(el => {
    el.addEventListener("input", () => {
        el.classList.toggle("valid", el.checkValidity());
    });
});

/* VISUAL SUBMIT FEEDBACK (NON-BLOCKING) */
document.getElementById("submitBtn")?.addEventListener("click", () => {
    document.getElementById("loader").style.display = "block";
    document.getElementById("processingText").style.display = "block";
});

updateEMI();
