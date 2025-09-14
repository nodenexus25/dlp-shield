// fake-document-verifier.js

document.addEventListener("DOMContentLoaded", () => {
  const docFile = document.getElementById("docFile");
  const previewImage = document.getElementById("previewImage");
  const previewPDF = document.getElementById("previewPDF");
  const previewContainer = document.getElementById("previewContainer");
  const verifyForm = document.getElementById("verifyForm");
  const resultBox = document.getElementById("result");
  const exportBtn = document.getElementById("exportPDF");

  // Show preview
  docFile.addEventListener("change", () => {
    const file = docFile.files[0];
    if (!file) return;

    const url = URL.createObjectURL(file);
    previewImage.classList.add("hidden");
    previewPDF.classList.add("hidden");
    previewContainer.classList.remove("hidden");

    if (file.type === "application/pdf") {
      previewPDF.src = url;
      previewPDF.classList.remove("hidden");
    } else if (file.type.startsWith("image/")) {
      previewImage.src = url;
      previewImage.classList.remove("hidden");
    }
  });

  // Submit form and verify document
  verifyForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const file = docFile.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append("file", file);

    const res = await fetch("http://localhost:8000/verify-document", {
      method: "POST",
      body: formData
    });

    const data = await res.json();

    document.getElementById("status").textContent = data.status;
    document.getElementById("docType").textContent = data.detected_type || "Unknown";
    document.getElementById("reason").textContent = data.reason || "No issues detected.";
    document.getElementById("timestamp").textContent = new Date().toLocaleString();
    resultBox.classList.remove("hidden");

    // Alert if fake or known match
    if (data.status.toLowerCase() === "fake" || data.match_found) {
      alert(`⚠️ Warning: This document is ${data.status.toLowerCase() === "fake" ? "Fake" : "previously flagged"}.\nReason: ${data.reason}`);
      
      // Send alert to backend
      await fetch("http://localhost:8000/send-alert", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: "🚨 Fake/Illegal Document Detected",
          message: `A ${data.detected_type} was flagged. Reason: ${data.reason}`,
          type: "document",
          status: data.status,
          details: data.reason,
          timestamp: new Date().toISOString()
        })
      });
    }

    // Export as PDF
    exportBtn.onclick = () => {
      const { jsPDF } = window.jspdf;
      const doc = new jsPDF();

      doc.setFontSize(16);
      doc.text("🛡️ Fake Document Analysis Report", 20, 20);
      doc.setFontSize(12);
      doc.text(`Status: ${data.status}`, 20, 40);
      doc.text(`Type: ${data.detected_type}`, 20, 50);
      doc.text(`Reason: ${data.reason}`, 20, 60);
      doc.text(`Timestamp: ${new Date().toLocaleString()}`, 20, 70);
      doc.save("FakeDoc_Report.pdf");
    };
  });
});
