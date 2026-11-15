const footerYear = document.querySelector("[data-current-year]");
if (footerYear) {
  footerYear.textContent = new Date().getFullYear();
}
