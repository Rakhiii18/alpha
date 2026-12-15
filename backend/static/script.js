// ==========================================
// CAPTUREMOMENTS - MAIN JAVASCRIPT
// ==========================================


// 1. MOBILE NAVIGATION

const menuToggle = document.getElementById("menuToggle");
const mainNav = document.getElementById("mainNav");

if (menuToggle && mainNav) {
  menuToggle.addEventListener("click", () => {
    const isOpen = mainNav.classList.toggle("open");
    menuToggle.setAttribute("aria-expanded", String(isOpen));
  });

  mainNav.querySelectorAll("a").forEach(link => {
    link.addEventListener("click", () => {
      mainNav.classList.remove("open");
      menuToggle.setAttribute("aria-expanded", "false");

      mainNav.querySelectorAll("a").forEach(item => {
        item.classList.remove("active");
      });

      link.classList.add("active");
    });
  });
}


// 2. TOAST MESSAGES

const toast = document.getElementById("toast");
let toastTimer;

function showToast(message) {
  if (!toast) return;

  toast.textContent = message;
  toast.classList.add("show");

  clearTimeout(toastTimer);

  toastTimer = setTimeout(() => {
    toast.classList.remove("show");
  }, 3500);
}


// 3. LOGIN AND SIGNUP POPUPS

function openModal(modalId) {
  const modal = document.getElementById(modalId);

  if (!modal) return;

  modal.classList.add("open");
  modal.setAttribute("aria-hidden", "false");
}

function closeModal(modal) {
  modal.classList.remove("open");
  modal.setAttribute("aria-hidden", "true");
}

document.querySelectorAll("[data-modal]").forEach(button => {
  button.addEventListener("click", () => {
    openModal(button.dataset.modal);
  });
});

document.querySelectorAll(".modal").forEach(modal => {
  const closeButton = modal.querySelector(".modal-close");

  if (closeButton) {
    closeButton.addEventListener("click", () => {
      closeModal(modal);
    });
  }

  modal.addEventListener("click", event => {
    if (event.target === modal) {
      closeModal(modal);
    }
  });
});

document.addEventListener("keydown", event => {
  if (event.key === "Escape") {
    document.querySelectorAll(".modal.open").forEach(modal => {
      closeModal(modal);
    });
  }
});


// 4. SEND FORMS WITHOUT LEAVING THE HOMEPAGE

async function submitForm(form, successCallback) {
  const submitButton = form.querySelector('button[type="submit"]');

  if (submitButton) {
    submitButton.disabled = true;
  }

  try {
    const response = await fetch(form.action, {
      method: "POST",
      body: new FormData(form),
      headers: {
        "X-Requested-With": "XMLHttpRequest",
        "Accept": "application/json"
      }
    });

    const result = await response.json();

    if (!response.ok || !result.success) {
      showToast(result.message || "Something went wrong. Please try again.");
      return;
    }

    showToast(result.message);

    if (successCallback) {
      successCallback(result);
    }

  } catch (error) {
    showToast("Unable to connect to the server. Please try again.");
    console.error("Form submission error:", error);

  } finally {
    if (submitButton) {
      submitButton.disabled = false;
    }
  }
}


// 5. LOGIN FORM

const loginForm = document.getElementById("loginForm");

if (loginForm) {
  loginForm.addEventListener("submit", event => {
    event.preventDefault();

    submitForm(loginForm, () => {
      closeModal(document.getElementById("loginModal"));
      loginForm.reset();
    });
  });
}


// 6. SIGNUP FORM

const signupForm = document.getElementById("signupForm");

if (signupForm) {
  signupForm.addEventListener("submit", event => {
    event.preventDefault();

    const password = signupForm.querySelector('[name="password"]').value;
    const confirmPassword = signupForm.querySelector('[name="confirm_password"]').value;

    if (password !== confirmPassword) {
      showToast("Passwords do not match.");
      return;
    }

    submitForm(signupForm, () => {
      closeModal(document.getElementById("signupModal"));
      signupForm.reset();
    });
  });
}


// 7. BOOKING FORM

const bookingForm = document.getElementById("bookingForm");

if (bookingForm) {
  bookingForm.addEventListener("submit", event => {
    event.preventDefault();

    submitForm(bookingForm, () => {
      bookingForm.reset();
    });
  });
}


// 8. PREVENT PAST DATES

const dateInput = document.getElementById("bookingDate");

if (dateInput) {
  const today = new Date();

  const localToday = new Date(
    today.getTime() - today.getTimezoneOffset() * 60000
  ).toISOString().split("T")[0];

  dateInput.min = localToday;
}


// 9. PHOTOGRAPHER SEARCH

const searchButton = document.getElementById("searchButton");

if (searchButton) {
  searchButton.addEventListener("click", () => {

    const term = prompt("Search photographer name or specialty:");

    if (term === null) return;

    const query = term.trim().toLowerCase();

    let visibleCount = 0;

    document.querySelectorAll(".photographer-card").forEach(card => {
      const match = card.textContent.toLowerCase().includes(query);

      card.style.display = match ? "" : "none";

      if (match) {
        visibleCount++;
      }
    });

    const emptyMessage = document.getElementById("searchEmpty");

    if (emptyMessage) {
      emptyMessage.hidden = visibleCount !== 0;
    }

    document.getElementById("photographers").scrollIntoView({
      behavior: "smooth"
    });
  });
}