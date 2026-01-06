// DETECTIFY - Frontend JavaScript

let lastImagePath = null;
let ttsEnabled = true;

// ==================== Utility Functions ====================

function updateStatus(message, type = 'info') {
    const statusText = document.getElementById('statusText');
    const statusIndicator = document.getElementById('statusIndicator');
    
    statusText.textContent = message;
    
    statusIndicator.style.background = {
        'success': '#10b981',
        'error': '#ef4444',
        'info': '#0ea5e9',
        'warning': '#f59e0b'
    }[type] || '#0ea5e9';
}

function showAlert(message, type = 'info') {
    alert(`[${type.toUpperCase()}] ${message}`);
}

function addResult(label, value, type = 'info') {
    const resultsList = document.getElementById('resultsList');
    
    // Remove placeholder if exists
    const placeholder = resultsList.querySelector('.placeholder');
    if (placeholder) placeholder.remove();
    
    const resultItem = document.createElement('div');
    resultItem.className = `result-item ${type}`;
    resultItem.innerHTML = `
        <div>
            <div class="result-label">${label}</div>
            <div class="result-value">${value}</div>
        </div>
        <i class="fas fa-check-circle"></i>
    `;
    
    resultsList.insertBefore(resultItem, resultsList.firstChild);
}

function speak(text) {
    if (!ttsEnabled) return;
    
    fetch('/api/speak', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text })
    }).catch(err => console.error('TTS Error:', err));
}

// ==================== Camera & Capture ====================

async function captureCamera() {
    updateStatus('Capturing...', 'info');
    
    try {
        const response = await fetch('/api/camera/capture', { method: 'POST' });
        const data = await response.json();
        
        if (!data.success) {
            updateStatus('Capture failed: ' + data.message, 'error');
            showAlert(data.message, 'error');
            return;
        }
        
        lastImagePath = data.filepath;
        displayImage(data.image);
        updateStatus('Captured', 'success');
        speak('Photo captured successfully');
        addResult('Capture', 'Image ready for detection', 'info');
        
    } catch (error) {
        updateStatus('Error: ' + error.message, 'error');
        showAlert('Capture error: ' + error.message, 'error');
    }
}

function displayImage(base64Image) {
    const preview = document.getElementById('previewImage');
    preview.src = 'data:image/jpeg;base64,' + base64Image;
}

// ==================== Detection Functions ====================

async function scanMedicine() {
    if (!lastImagePath) {
        updateStatus('Capture an image first', 'warning');
        showAlert('Please capture an image first using the Capture button', 'warning');
        return;
    }
    
    updateStatus('Scanning medication...', 'info');
    
    try {
        const response = await fetch('/api/detect/medicine', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ filepath: lastImagePath })
        });
        
        const data = await response.json();
        
        if (!data.success) {
            updateStatus('Medicine scan failed', 'error');
            showAlert(data.message, 'error');
            return;
        }
        
        updateStatus('Medicine detected', 'success');
        addResult('Medication', `${data.medication} ${data.dosage}`, 'medicine');
        addResult('Instructions', data.instructions, 'medicine');
        speak(`Detected ${data.medication} ${data.dosage}. ${data.instructions}`);
        
    } catch (error) {
        updateStatus('Error: ' + error.message, 'error');
        showAlert('Scan error: ' + error.message, 'error');
    }
}

async function scanCurrency() {
    if (!lastImagePath) {
        updateStatus('Capture an image first', 'warning');
        showAlert('Please capture an image first', 'warning');
        return;
    }
    
    updateStatus('Scanning currency...', 'info');
    
    try {
        const response = await fetch('/api/detect/currency', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ filepath: lastImagePath })
        });
        
        const data = await response.json();
        
        if (!data.success) {
            updateStatus('Currency scan failed', 'error');
            showAlert(data.message, 'error');
            return;
        }
        
        updateStatus('Currency detected', 'success');
        addResult('Denominations', data.denominations.join(', '), 'currency');
        addResult('Total', `${data.total} ${data.currency}`, 'currency');
        speak(`Detected ${data.denominations.join(', ')}. Total ${data.total} rupees`);
        
    } catch (error) {
        updateStatus('Error: ' + error.message, 'error');
        showAlert('Scan error: ' + error.message, 'error');
    }
}

async function detectObjects() {
    if (!lastImagePath) {
        updateStatus('Capture an image first', 'warning');
        showAlert('Please capture an image first', 'warning');
        return;
    }
    
    updateStatus('Detecting objects...', 'info');
    
    try {
        const response = await fetch('/api/detect/objects', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ filepath: lastImagePath })
        });
        
        const data = await response.json();
        
        if (!data.success) {
            updateStatus('Detection failed', 'error');
            showAlert(data.message, 'error');
            return;
        }
        
        updateStatus(`Found ${data.count} objects`, 'success');
        
        if (data.count === 0) {
            addResult('Detection', 'No objects detected', 'info');
            speak('No objects detected in the image');
        } else {
            addResult('Objects Found', data.count.toString(), 'object');
            data.detections.forEach((det, idx) => {
                addResult(`${det.class}`, `${(det.confidence * 100).toFixed(1)}%`, 'object');
                if (idx === 0) speak(`Detected ${det.class}`);
            });
        }
        
    } catch (error) {
        updateStatus('Error: ' + error.message, 'error');
        showAlert('Detection error: ' + error.message, 'error');
    }
}

// ==================== File Upload ====================

async function handleFileUpload(event) {
    const file = event.target.files[0];
    if (!file) return;
    
    updateStatus('Uploading...', 'info');
    
    const formData = new FormData();
    formData.append('file', file);
    
    try {
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (!data.success) {
            updateStatus('Upload failed', 'error');
            showAlert(data.message, 'error');
            return;
        }
        
        lastImagePath = data.filepath;
        displayImage(data.image);
        updateStatus('File uploaded', 'success');
        speak('File uploaded successfully');
        addResult('Upload', file.name, 'info');
        
    } catch (error) {
        updateStatus('Upload error', 'error');
        showAlert('Upload error: ' + error.message, 'error');
    }
    
    // Reset input
    event.target.value = '';
}

// ==================== Settings ====================

function toggleSettings() {
    const modal = document.getElementById('settingsModal');
    modal.style.display = modal.style.display === 'none' ? 'flex' : 'none';
}

document.addEventListener('DOMContentLoaded', () => {
    // TTS toggle
    const ttsToggle = document.getElementById('ttsToggle');
    if (ttsToggle) {
        ttsToggle.addEventListener('change', (e) => {
            ttsEnabled = e.target.checked;
            speak(ttsEnabled ? 'Text to speech enabled' : '');
        });
    }
    
    // Confidence slider
    const confidenceSlider = document.getElementById('confidenceSlider');
    if (confidenceSlider) {
        confidenceSlider.addEventListener('input', (e) => {
            document.getElementById('confidenceValue').textContent = e.target.value + '%';
        });
    }
    
    // Close modal on outside click
    document.addEventListener('click', (e) => {
        const modal = document.getElementById('settingsModal');
        if (e.target === modal) {
            toggleSettings();
        }
    });
    
    // Check API health
    checkHealth();
    
    // Speak welcome message
    speak('Welcome to DETECTIFY');
});

async function checkHealth() {
    try {
        const response = await fetch('/api/health');
        const data = await response.json();
        if (data.status === 'healthy') {
            updateStatus('Ready', 'success');
        }
    } catch (error) {
        updateStatus('Offline', 'error');
    }
}

function clearAll() {
    if (confirm('Clear all results and image?')) {
        lastImagePath = null;
        document.getElementById('previewImage').src = 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" width="400" height="300"%3E%3Crect fill="%23f0f0f0" width="400" height="300"/%3E%3Ctext x="50%25" y="50%25" font-size="20" fill="%23999" text-anchor="middle" dominant-baseline="middle"%3ECamera Preview%3C/text%3E%3C/svg%3E';
        
        const resultsList = document.getElementById('resultsList');
        resultsList.innerHTML = '<p class="placeholder">No detections yet</p>';
        
        updateStatus('Cleared', 'info');
        speak('All data cleared');
        toggleSettings();
    }
}
