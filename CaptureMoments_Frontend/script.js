const menuToggle = document.getElementById("menuToggle");
const mainNav = document.getElementById("mainNav");

menuToggle.addEventListener("click", () => {
  const isOpen = mainNav.classList.toggle("open");
  menuToggle.setAttribute("aria-expanded", String(isOpen));
});

mainNav.querySelectorAll("a").forEach(link => {
  link.addEventListener("click", () => {
    mainNav.classList.remove("open");
    menuToggle.setAttribute("aria-expanded", "false");
    mainNav.querySelectorAll("a").forEach(item => item.classList.remove("active"));
    link.classList.add("active");
  });
});

const toast = document.getElementById("toast");
let toastTimer;
function showToast(message) {
  toast.textContent = message;
  toast.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove("show"), 3000);
}

document.querySelectorAll("[data-modal]").forEach(button => {
  button.addEventListener("click", () => {
    const modal = document.getElementById(button.dataset.modal);
    modal.classList.add("open");
    modal.setAttribute("aria-hidden", "false");
  });
});

document.querySelectorAll(".modal").forEach(modal => {
  modal.querySelector(".modal-close").addEventListener("click", () => {
    modal.classList.remove("open");
    modal.setAttribute("aria-hidden", "true");
  });
  modal.addEventListener("click", event => {
    if (event.target === modal) {
      modal.classList.remove("open");
      modal.setAttribute("aria-hidden", "true");
    }
  });
});

document.querySelectorAll(".demo-auth").forEach(form => {
  form.addEventListener("submit", event => {
    event.preventDefault();
    showToast("This is a preview. Login and signup will work after backend integration.");
    form.closest(".modal").classList.remove("open");
  });
});

document.getElementById("bookingForm").addEventListener("submit", event => {
  event.preventDefault();
  showToast("Booking form preview submitted. Backend connection comes next!");
  event.target.reset();
});

// Prevent selecting a date in the past.
const dateInput = document.getElementById("bookingDate");
const today = new Date();
const localToday = new Date(today.getTime() - today.getTimezoneOffset() * 60000)
  .toISOString().split("T")[0];
dateInput.min = localToday;

// Search is a simple frontend preview filter.
document.getElementById("searchButton").addEventListener("click", () => {
  const term = prompt("Search photographer name or specialty:");
  if (term === null) return;
  const query = term.trim().toLowerCase();
  let visibleCount = 0;
  document.querySelectorAll(".photographer-card").forEach(card => {
    const match = card.textContent.toLowerCase().includes(query);
    card.style.display = match ? "" : "none";
    if (match) visibleCount++;
  });
  document.getElementById("searchEmpty").hidden = visibleCount !== 0;
  document.getElementById("photographers").scrollIntoView({ behavior: "smooth" });
  if (!query) document.querySelectorAll(".photographer-card").forEach(card => card.style.display = "");
});
