// script.js

// 1️⃣ Add a welcome message when the page loads
window.addEventListener("load", () => {
  console.log("Welcome to BeyondChats Learning Hub!");
});

// 2️⃣ Example: Show which page you’re on
const pageTitle = document.title;
if (pageTitle.includes("Quiz")) {
  console.log("You're on the Quiz Generator page.");
}

// 3️⃣ Example: Store user’s last visited page
localStorage.setItem("lastPage", window.location.pathname);

// 4️⃣ Example: Fetch data from backend (once you connect)
async function getPdfs() {
  const res = await fetch("http://localhost:8080/api/pdfs");
  const pdfs = await res.json();
  console.log("Uploaded PDFs:", pdfs);
}

// Uncomment to test once backend is live
// getPdfs();
