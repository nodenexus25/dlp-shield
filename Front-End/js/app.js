const uploadForm = document.getElementById("uploadForm");
if (uploadForm) {
  uploadForm.addEventListener("submit", async (e) => {
  e.preventDefault();

  const fileInput = document.getElementById("file");
  if (!fileInput.files[0]) {
    alert("Please select a file to upload.");
    return;
  }

  const formData = new FormData();
  formData.append("file", fileInput.files[0]);

  const resultBox = document.getElementById("result");
  const statusText = document.getElementById("scanStatus");

  // Reset result box
  resultBox.className = "mt-8 p-6 rounded-xl shadow-xl hidden";
  statusText.textContent = "";

  try {
    const data = await API_CONFIG.fetch('SCAN', {
      method: "POST",
      body: formData,
    });

    // Response is already parsed by API_CONFIG.fetch

    resultBox.classList.remove("hidden");
    resultBox.classList.remove("bg-green-900", "bg-yellow-900", "bg-red-900");
    resultBox.classList.remove("border-green-500", "border-yellow-500", "border-red-600");

    // Set result color & message
    if (data.status === "Safe") {
      resultBox.classList.add("bg-green-900", "border-l-4", "border-green-500");
      statusText.textContent = "✅ Safe – No sensitive content found.";
    } else if (data.status === "Sensitive") {
      resultBox.classList.add("bg-yellow-900", "border-l-4", "border-yellow-500");
      statusText.textContent = "⚠️ Sensitive Information Detected!";
    } else if (data.status === "Critical") {
      resultBox.classList.add("bg-red-900", "border-l-4", "border-red-600");
      statusText.textContent = "🚨 Critical Leak Detected!";
    }

    // Show detailed findings
    if (data.findings && data.findings.length > 0) {
      const findingsList = data.findings.map(f => `🔍 ${f[0]}: ${f[1].length} match(es)`).join("\n");
      alert("🧠 Detailed Findings:\n\n" + findingsList);
    }

  } catch (error) {
    alert("❌ Failed to connect to server. Make sure FastAPI is running.");
    console.error(error);
  }
  });
}
