// leaked-data-checker.js

document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("leakForm");
  const resultBox = document.getElementById("result");
  const breachTable = document.getElementById("breachTable");
  const leakChartCanvas = document.getElementById("leakChart");
  const leakAdvice = document.getElementById("leakAdvice");
  const leakStatus = document.getElementById("leakStatus");
  const leakCount = document.getElementById("leakCount");
  const leakDetails = document.getElementById("leakDetails");
  let chartInstance = null;
  let currentData = null;

  const adviceMap = {
    email: "Reset passwords & enable 2FA on all accounts.",
    phone: "Avoid answering suspicious calls or messages.",
    aadhar: "Use masked Aadhaar where possible. Report misuse.",
    pan: "Watch financial activity and credit usage.",
    passport: "Don't share online. Report misuse if needed.",
    ip: "Consider changing IP or using a VPN."
  };

  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const type = document.getElementById("type").value;
    const value = document.getElementById("value").value;
    const email = document.getElementById("email").value;

    leakStatus.textContent = "⏳ Scanning...";
    breachTable.innerHTML = "";
    resultBox.classList.remove("hidden");

    try {
      const res = await fetch("http://localhost:8000/leaked-data", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ type, value, email })
      });

      const data = await res.json();
      currentData = data;

      leakStatus.textContent = data.leak_detected ? "🔴 Leaked" : "🟢 Safe";
      leakStatus.className = data.leak_detected ? "text-red-500" : "text-green-500";
      leakCount.textContent = data.leak_count || 0;
      leakDetails.textContent = data.data_types?.join(", ") || "-";
      leakAdvice.textContent = adviceMap[type] || "Stay cautious and monitor your data.";

      if (data.platform_details && data.platform_details.length > 0) {
        data.platform_details.forEach(entry => {
          const row = `
            <tr class="border-t border-gray-600 text-sm">
              <td class="px-3 py-2">${entry.platform}</td>
              <td class="px-3 py-2">${entry.breach_date || "Unknown"}</td>
              <td class="px-3 py-2">
                <a href="${entry.source || '#'}" target="_blank" class="text-blue-400 underline">Details</a>
              </td>
            </tr>`;
          breachTable.innerHTML += row;
        });
      }

      if (chartInstance) chartInstance.destroy();
      if (data.data_types && data.data_types.length > 0) {
        const ctx = leakChartCanvas.getContext("2d");
        chartInstance = new Chart(ctx, {
          type: "doughnut",
          data: {
            labels: data.data_types,
            datasets: [{
              label: "Leaked Data Types",
              data: data.data_types.map(() => 1),
              backgroundColor: ["#3B82F6", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6", "#14B8A6"]
            }]
          },
          options: {
            plugins: {
              legend: { labels: { color: "white" } }
            }
          }
        });
      }

      // Optional Email
      if (email) {
        await fetch("http://localhost:8000/email-leak-result", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ email, type, value, result: data })
        });
      }

    } catch (err) {
      leakStatus.textContent = "⚠️ Scan failed.";
      leakAdvice.textContent = "Check internet or backend server.";
    }
  });

  // PDF Export
  document.getElementById("downloadPDF").addEventListener("click", () => {
    if (!currentData) return;
    const { jsPDF } = window.jspdf;
    const doc = new jsPDF();

    doc.setFontSize(16);
    doc.text("Leak Report", 15, 20);

    doc.setFontSize(12);
    doc.text(`Status: ${currentData.leak_detected ? "Leaked" : "Safe"}`, 15, 35);
    doc.text(`Type: ${document.getElementById("type").value}`, 15, 45);
    doc.text(`Value: ${document.getElementById("value").value}`, 15, 55);
    doc.text(`Total Breaches: ${currentData.leak_count}`, 15, 65);
    doc.text(`Leaked Data Types: ${currentData.data_types?.join(", ")}`, 15, 75);

    if (currentData.platform_details) {
      doc.text("Breached Platforms:", 15, 90);
      currentData.platform_details.forEach((p, idx) => {
        const y = 100 + idx * 10;
        doc.text(`- ${p.platform} (${p.breach_date || "Unknown"})`, 18, y);
      });
    }

    doc.save("leak_report.pdf");
  });
});
