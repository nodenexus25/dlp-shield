// Get filename from URL
const urlParams = new URLSearchParams(window.location.search);
const filename = urlParams.get('id');

if (!filename) {
    alert('No scan ID provided');
    window.history.back();
}

// Fetch scan details
fetch(`http://127.0.0.1:8000/scan/${encodeURIComponent(filename)}`)
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            alert('Scan not found');
            window.history.back();
            return;
        }

        // Populate file info
        document.getElementById('fileName').textContent = data.filename;
        document.getElementById('fileType').textContent = data.filetype || 'Unknown';
        document.getElementById('fileSize').textContent = 'N/A'; // Not stored
        document.getElementById('scanId').textContent = data.id;
        document.getElementById('scanStatusBadge').textContent = data.result.status;
        document.getElementById('scanStatusBadge').className = `ml-2 px-2 py-1 rounded-full text-sm font-medium ${
            data.result.status === 'Critical' ? 'bg-red-100 text-red-800' :
            data.result.status === 'Sensitive' ? 'bg-yellow-100 text-yellow-800' :
            'bg-green-100 text-green-800'
        }`;
        document.getElementById('scanDuration').textContent = 'N/A'; // Not stored
        document.getElementById('scanTimestamp').textContent = new Date(data.timestamp).toLocaleString();

        // Summary counts
        const findings = data.result.findings || [];
        const critical = data.result.status === 'Critical' ? 1 : 0;
        const warning = data.result.status === 'Sensitive' ? 1 : 0;
        const safe = data.result.status === 'Safe' ? 1 : 0;
        const confidence = data.result.nlp_inference === 'critical' ? 90 : 95; // Example

        document.getElementById('criticalCount').textContent = critical;
        document.getElementById('warningCount').textContent = warning;
        document.getElementById('safeCount').textContent = safe;
        document.getElementById('confidenceScore').textContent = `${confidence}%`;

        // Pattern Matches
        const patternResults = document.getElementById('patternResults');
        if (findings.length > 0) {
            patternResults.innerHTML = findings.map(f => `
                <div class="flex justify-between items-center p-3 bg-gray-50 rounded">
                    <span class="font-medium">${f[0]}</span>
                    <span class="text-sm text-gray-600">${f[1].length} matches</span>
                </div>
            `).join('');
        } else {
            patternResults.innerHTML = '<p class="text-gray-500">No pattern matches found.</p>';
        }

        // NLP Analysis
        const nlpResults = document.getElementById('nlpResults');
        nlpResults.innerHTML = `
            <p class="text-sm">NLP Inference: <span class="font-medium ${data.result.nlp_inference === 'critical' ? 'text-red-600' : 'text-green-600'}">${data.result.nlp_inference}</span></p>
            <p class="text-sm text-gray-600">Content analysis completed using transformer model.</p>
        `;

        // Risk Assessment
        const riskResults = document.getElementById('riskResults');
        const riskLevel = data.result.status === 'Critical' ? 'High' : data.result.status === 'Sensitive' ? 'Medium' : 'Low';
        riskResults.innerHTML = `
            <p class="text-sm">Overall Risk: <span class="font-medium ${riskLevel === 'High' ? 'text-red-600' : riskLevel === 'Medium' ? 'text-yellow-600' : 'text-green-600'}">${riskLevel}</span></p>
            <p class="text-sm text-gray-600">Based on pattern matches and NLP analysis.</p>
        `;

        // Technical Analysis
        document.getElementById('scanEnginesContainer').innerHTML = `
            <div class="flex items-center">
                <span class="w-2 h-2 bg-green-500 rounded-full mr-2"></span>
                <span>Pattern Matching Engine</span>
            </div>
            <div class="flex items-center">
                <span class="w-2 h-2 bg-green-500 rounded-full mr-2"></span>
                <span>NLP Analysis Engine</span>
            </div>
        `;
        document.getElementById('processingDetailsContainer').innerHTML = `
            <div>Text Extraction: Completed</div>
            <div>Pattern Scanning: ${findings.length} patterns checked</div>
            <div>NLP Processing: ${data.result.nlp_inference}</div>
        `;

        // Charts
        const threatData = {
            labels: ['Critical', 'Warnings', 'Safe'],
            datasets: [{
                data: [critical, warning, safe],
                backgroundColor: ['#ef4444', '#f59e0b', '#10b981']
            }]
        };
        new Chart(document.getElementById('threatChart'), {
            type: 'pie',
            data: threatData
        });

        const confidenceData = {
            labels: ['Confidence'],
            datasets: [{
                label: 'Score',
                data: [confidence],
                backgroundColor: ['#3b82f6']
            }]
        };
        new Chart(document.getElementById('confidenceChart'), {
            type: 'bar',
            data: confidenceData,
            options: {
                scales: {
                    y: { beginAtZero: true, max: 100 }
                }
            }
        });

        // Recommendations
        const recommendations = document.getElementById('recommendationsContainer');
        if (data.result.status === 'Critical') {
            recommendations.innerHTML = `
                <div class="p-3 bg-red-50 rounded">
                    <p class="text-sm font-medium text-red-800">Immediate Action Required</p>
                    <p class="text-sm text-red-600">Quarantine the file and review access logs.</p>
                </div>
            `;
        } else if (data.result.status === 'Sensitive') {
            recommendations.innerHTML = `
                <div class="p-3 bg-yellow-50 rounded">
                    <p class="text-sm font-medium text-yellow-800">Review Recommended</p>
                    <p class="text-sm text-yellow-600">Verify the content and consider encryption.</p>
                </div>
            `;
        } else {
            recommendations.innerHTML = `
                <div class="p-3 bg-green-50 rounded">
                    <p class="text-sm font-medium text-green-800">File is Safe</p>
                    <p class="text-sm text-green-600">No further action needed.</p>
                </div>
            `;
        }

        // Download - since temp file, disable
        const downloadBtn = document.getElementById('download-btn');
        downloadBtn.textContent = 'Download Unavailable';
        downloadBtn.classList.add('opacity-50', 'cursor-not-allowed');
        downloadBtn.onclick = (e) => e.preventDefault();
    })
    .catch(error => {
        console.error('Error fetching scan details:', error);
        alert('Failed to load scan details');
    });
