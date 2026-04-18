/**
 * main.js — FitMantra AI Frontend Interactions
 *
 * Features:
 *   - Live BMI calculator with category colour-coding
 *   - Real-time symptom tag extraction from textarea
 *   - Form submit spinner / loading state
 *   - Meal accordion (open/close)
 *   - Scroll-reveal animations on result cards
 */

// ─────────────────────────────────────────────
// BMI Live Calculator
// ─────────────────────────────────────────────

const weightInput = document.getElementById("weight");
const heightInput = document.getElementById("height");
const bmiPreview  = document.getElementById("bmiPreview");
const bmiValue    = document.getElementById("bmiValue");
const bmiCat      = document.getElementById("bmiCat");

const BMI_CATEGORIES = [
  { max: 18.5, label: "Underweight", color: "#f7971e" },
  { max: 25.0, label: "Normal",      color: "#43e97b" },
  { max: 30.0, label: "Overweight",  color: "#f7971e" },
  { max:  Infinity, label: "Obese",  color: "#ff6b6b" },
];

function calcBMI() {
  const w = parseFloat(weightInput?.value);
  const h = parseFloat(heightInput?.value);
  if (!w || !h || h <= 0 || w <= 0) {
    if (bmiPreview) bmiPreview.style.display = "none";
    return;
  }
  const hm  = h / 100;
  const bmi = (w / (hm * hm)).toFixed(1);
  const cat = BMI_CATEGORIES.find(c => parseFloat(bmi) < c.max);

  if (bmiPreview) bmiPreview.style.display = "flex";
  if (bmiValue) {
    bmiValue.textContent  = bmi;
    bmiValue.style.color  = cat.color;
  }
  if (bmiCat) bmiCat.textContent = `— ${cat.label}`;
}

weightInput?.addEventListener("input", calcBMI);
heightInput?.addEventListener("input", calcBMI);


// ─────────────────────────────────────────────
// Symptom Tag Extractor
// ─────────────────────────────────────────────

const KNOWN_SYMPTOMS = [
  "knee pain", "knee", "back pain", "back", "shoulder", "ankle",
  "neck", "hip", "wrist", "fatigue", "tired", "exhausted",
  "low energy", "weakness", "stress", "anxiety", "dizzy",
  "breathless", "diabetes", "thyroid", "pcod", "pcos",
  "cholesterol", "obesity", "insomnia", "poor sleep", "depression",
];

const symptomsInput = document.getElementById("symptoms");
const symptomsTagsEl = document.getElementById("symptomTags");

function extractTags() {
  if (!symptomsInput || !symptomsTagsEl) return;
  const text = symptomsInput.value.toLowerCase();
  symptomsTagsEl.innerHTML = "";
  const found = new Set();

  KNOWN_SYMPTOMS.forEach(sym => {
    if (text.includes(sym) && !found.has(sym)) {
      found.add(sym);
      const span = document.createElement("span");
      span.className = "sym-tag";
      span.textContent = sym;
      symptomsTagsEl.appendChild(span);
    }
  });
}

symptomsInput?.addEventListener("input", extractTags);


// ─────────────────────────────────────────────
// Form Submit — Loading State
// ─────────────────────────────────────────────

const form      = document.getElementById("fitnessForm");
const submitBtn = document.getElementById("submitBtn");
const btnText   = submitBtn?.querySelector(".btn-text");
const btnLoader = submitBtn?.querySelector(".btn-loader");

form?.addEventListener("submit", (e) => {
  // Basic validation
  const age    = document.getElementById("age")?.value;
  const weight = document.getElementById("weight")?.value;
  const height = document.getElementById("height")?.value;

  if (!age || !weight || !height) {
    e.preventDefault();
    showError("Please fill in Age, Weight, and Height.");
    return;
  }

  if (age < 10 || age > 100 || weight < 20 || height < 100) {
    e.preventDefault();
    showError("Please enter realistic values for Age, Weight, and Height.");
    return;
  }

  // Show spinner
  if (submitBtn) submitBtn.disabled = true;
  if (btnText)   btnText.style.display   = "none";
  if (btnLoader) {
    btnLoader.style.display = "inline-flex";
    btnLoader.innerHTML = '<span class="spinner"></span> Generating your plan...';
  }
});

function showError(msg) {
  let existing = document.querySelector(".alert-error");
  if (existing) existing.remove();

  const div = document.createElement("div");
  div.className = "alert alert-error";
  div.textContent = `⚠️ ${msg}`;

  const formHeader = document.querySelector(".form-header");
  formHeader?.insertAdjacentElement("afterend", div);

  div.scrollIntoView({ behavior: "smooth", block: "center" });
}


// ─────────────────────────────────────────────
// Meal Accordion (result page)
// ─────────────────────────────────────────────

function toggleMeal(btn) {
  const card = btn.closest(".meal-card");
  if (!card) return;

  const isOpen = card.classList.contains("open");

  // Close all
  document.querySelectorAll(".meal-card.open").forEach(c => c.classList.remove("open"));

  // Open clicked one (unless it was already open)
  if (!isOpen) card.classList.add("open");
}

// Auto-open first meal card on result page
window.addEventListener("DOMContentLoaded", () => {
  const first = document.querySelector(".meal-card");
  if (first) first.classList.add("open");

  // Scroll-reveal animations for day cards
  initScrollReveal();
});


// ─────────────────────────────────────────────
// Scroll-reveal for Result Cards
// ─────────────────────────────────────────────

function initScrollReveal() {
  const cards = document.querySelectorAll(".day-card, .profile-card, .warning-card");
  if (!cards.length) return;

  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry, i) => {
      if (entry.isIntersecting) {
        entry.target.style.animationDelay = `${i * 60}ms`;
        entry.target.classList.add("revealed");
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.1 });

  cards.forEach(card => {
    card.style.opacity = "0";
    card.style.transform = "translateY(20px)";
    card.style.transition = "opacity 0.4s ease, transform 0.4s ease";
    observer.observe(card);
  });
}

// Inject revealed style
const style = document.createElement("style");
style.textContent = `
  .revealed {
    opacity: 1 !important;
    transform: translateY(0) !important;
  }
`;
document.head.appendChild(style);


// ─────────────────────────────────────────────
// Goal Card Visual Feedback
// ─────────────────────────────────────────────

document.querySelectorAll(".goal-card, .lifestyle-card").forEach(card => {
  const radio = card.querySelector("input[type='radio']");
  radio?.addEventListener("change", () => {
    // Pulse animation on select
    const inner = card.querySelector(".goal-card-inner, .lifestyle-inner");
    if (inner) {
      inner.style.transform = "scale(1.04)";
      setTimeout(() => { inner.style.transform = ""; }, 200);
    }
  });
});
