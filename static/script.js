// DETECTIFY - Dashboard Script with Authentication

// Check authentication on load
window.addEventListener('DOMContentLoaded', async () => {
    await checkAuth();
    initializeApp();
});

// Check if user is authenticated
async function checkAuth() {
    try {
        const response = await fetch('/api/auth/check');
        const data = await response.json();

        if (!data.authenticated) {
            window.location.href = '/login';
            return;
        }

        // Load user info
        document.getElementById('userName').textContent = data.user.username;
    } catch (error) {
        console.error('Auth check failed:', error);
        window.location.href = '/login';
    }
}

// Initialize app
function initializeApp() {
    setupEventListeners();
    updateStatus('Ready');
}

// Setup event listeners
function setupEventListeners() {
    document.getElementById('medicineBtn').addEventListener('click', activateMedicineMode);
    document.getElementById('currencyBtn').addEventListener('click', activateCurrencyMode);
    document.getElementById('objectBtn').addEventListener('click', activateObjectMode);
    document.getElementById('cameraInput').addEventListener('change', handleImageCapture);
    
    // Unified live feed listener
    document.getElementById('liveFeedBtn').addEventListener('click', startLiveDetection);
}

// Global state for camera
let cameraActive = false;
let detectionFrameInterval = null;
let lastSpokenDetection = null;
let lastDisplayedDetections = {};  // Track last detection to avoid duplicates
let speechSynthesis = window.speechSynthesis;  // Web Speech API

// Settings
let ttsEnabled = true;
let confidenceThreshold = 0.50;
let autoSaveDetections = true;
let showDetectionOverlay = true;
let detectionMode = 'all';  // all, objects, persons

// Activate medicine detection mode
async function activateMedicineMode() {
    document.getElementById('cameraInput').click();
    window.currentMode = 'medicine';
    updateStatus('Medicine Mode - Select image');
}

// Activate currency detection mode
async function activateCurrencyMode() {
    document.getElementById('cameraInput').click();
    window.currentMode = 'currency';
    updateStatus('Currency Mode - Select image');
}

// Activate object detection mode
async function activateObjectMode() {
    document.getElementById('cameraInput').click();
    window.currentMode = 'object';
    updateStatus('Object Detection Mode - Select image');
}

// ==================== LIVE CAMERA DETECTION ====================

// Speak detection result using Web Speech API
function speakDetection(text) {
    if (!speechSynthesis || !text) return;
    
    // Don't speak the same detection multiple times in quick succession
    if (lastSpokenDetection === text) return;
    lastSpokenDetection = text;
    
    // Cancel any ongoing speech
    speechSynthesis.cancel();
    
    // Create utterance
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 0.9;
    utterance.pitch = 1;
    utterance.volume = 1;
    
    // Speak
    try {
        speechSynthesis.speak(utterance);
    } catch (error) {
        console.error('Speech synthesis error:', error);
    }
}

// Reset spoken detection after timeout
function resetSpokenDetection() {
    setTimeout(() => {
        lastSpokenDetection = null;
    }, 3000);  // Reset after 3 seconds
}

// ==================== LIVE CAMERA DETECTION ====================

// Start unified live detection for all object types
async function startLiveDetection() {
    if (cameraActive) {
        // Stop camera
        await stopLiveDetection();
    } else {
        // Start camera
        try {
            const video = document.getElementById('cameraVideo');
            
            // Request camera access
            const stream = await navigator.mediaDevices.getUserMedia({
                video: { facingMode: 'environment' }
            });
            
            video.srcObject = stream;
            video.style.display = 'block';
            document.getElementById('previewImage').style.display = 'none';
            
            cameraActive = true;
            
            // Update button text
            updateLiveFeedButton();
            updateStatus('🎥 Live Feed Active - Click to Capture Snapshot for Detection');
            
            // Start detection on frames
            video.onloadedmetadata = () => {
                video.play();
                startFrameDetection();
            };
            
        } catch (error) {
            console.error('Camera error:', error);
            updateStatus('✗ Camera access denied. Please allow camera permissions.');
        }
    }
}

// Stop live detection
async function stopLiveDetection() {
    cameraActive = false;
    
    // Stop frame detection loop
    if (detectionFrameInterval) {
        clearInterval(detectionFrameInterval);
        detectionFrameInterval = null;
    }
    
    // Stop video stream
    const video = document.getElementById('cameraVideo');
    if (video.srcObject) {
        video.srcObject.getTracks().forEach(track => track.stop());
    }
    
    video.style.display = 'none';
    document.getElementById('previewImage').style.display = 'block';
    
    // Notify backend
    try {
        await fetch('/api/camera/stop', { method: 'POST' });
    } catch (error) {
        console.error('Error stopping camera:', error);
    }
    
    updateLiveFeedButton();
    updateStatus('Camera stopped');
}

// Start frame-by-frame detection (unified for all types)
function startFrameDetection() {
    const video = document.getElementById('cameraVideo');
    const canvas = document.getElementById('canvasPreview');
    const ctx = canvas.getContext('2d');
    
    // Set canvas size to match video
    canvas.width = video.videoWidth || 640;
    canvas.height = video.videoHeight || 480;
    
    // Add click handler to capture snapshot
    video.addEventListener('click', captureSnapshotFromLive);
    
    // Show continuous preview but don't detect continuously
    // Only show detection results when user captures snapshot
    let previewUpdateInterval = setInterval(() => {
        if (!cameraActive) {
            clearInterval(previewUpdateInterval);
            return;
        }
        
        try {
            // Draw current frame to canvas for preview
            ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        } catch (error) {
            console.error('Preview update error:', error);
        }
    }, 100);  // Update preview every 100ms
}

// Capture snapshot from live feed and perform detection
async function captureSnapshotFromLive() {
    if (!cameraActive) return;
    
    const video = document.getElementById('cameraVideo');
    const canvas = document.getElementById('canvasPreview');
    const ctx = canvas.getContext('2d');
    
    try {
        // Draw current frame to canvas
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
        
        updateStatus('📸 Snapshot captured - Processing...');
        
        // Convert canvas to blob for detection
        canvas.toBlob(async (blob) => {
            if (!blob) {
                updateStatus('✗ Failed to capture snapshot');
                return;
            }
            
            const formData = new FormData();
            formData.append('frame', blob, 'snapshot.jpg');
            formData.append('type', 'unified');
            formData.append('save', autoSaveDetections ? 'true' : 'false');  // Save if auto-save enabled
            
            try {
                const response = await fetch('/api/camera/frame', {
                    method: 'POST',
                    body: formData
                });
                
                if (response.ok) {
                    const data = await response.json();
                    
                    if (data.success) {
                        updateStatus('✅ Detection Complete');
                        
                        // Display detection results
                        displayResult({
                            type: data.detection_type || 'Detection',
                            result: data.result,
                            confidence: data.confidence,
                            timestamp: data.timestamp,
                            objects: data.objects,
                            persons: data.persons,
                            isSaved: autoSaveDetections
                        });
                        
                        // Speak the result
                        if (ttsEnabled) {
                            speakDetection(data.result);
                        }
                    } else {
                        updateStatus('✗ Detection failed: ' + data.error);
                    }
                } else {
                    updateStatus('✗ Server error in detection');
                }
            } catch (error) {
                console.error('Snapshot detection error:', error);
                updateStatus('✗ Error: ' + error.message);
            }
        }, 'image/jpeg', 0.9);  // 90% quality
        
    } catch (error) {
        console.error('Snapshot capture error:', error);
        updateStatus('✗ Failed to capture snapshot');
    }
}

// Update live feed button
function updateLiveFeedButton() {
    const btn = document.getElementById('liveFeedBtn');
    
    if (!btn) return;
    
    if (cameraActive) {
        btn.classList.add('active');
        btn.innerHTML = '<i class="fas fa-stop-circle"></i> Stop Live Feed';
    } else {
        btn.classList.remove('active');
        btn.innerHTML = '<i class="fas fa-video"></i> Start Live Feed';
    }
}

// ==================== END LIVE CAMERA ====================

// Handle image capture
async function handleImageCapture(event) {
    const file = event.target.files[0];
    if (!file) {
        updateStatus('✗ No file selected');
        return;
    }

    // Validate file type
    if (!['image/jpeg', 'image/png', 'image/jpg'].includes(file.type)) {
        updateStatus('✗ Invalid file type. Please use JPG or PNG');
        event.target.value = '';
        return;
    }

    // Validate file size (16MB max)
    if (file.size > 16 * 1024 * 1024) {
        updateStatus('✗ File too large. Max size: 16MB');
        event.target.value = '';
        return;
    }

    // Show preview
    const reader = new FileReader();
    reader.onload = (e) => {
        const preview = document.getElementById('previewImage');
        if (preview) {
            preview.src = e.target.result;
            preview.style.display = 'block';
        }
    };
    reader.onerror = () => {
        updateStatus('✗ Failed to read file');
    };
    reader.readAsDataURL(file);

    // Process based on mode
    try {
        switch (window.currentMode) {
            case 'medicine':
                await detectMedicine(file);
                break;
            case 'currency':
                await detectCurrency(file);
                break;
            case 'object':
                await detectObjects(file);
                break;
            default:
                updateStatus('✗ Invalid detection mode');
        }
    } catch (error) {
        console.error('Processing error:', error);
        updateStatus('✗ Error: ' + error.message);
    }

    // Reset input
    event.target.value = '';
}

// Detect medicine
async function detectMedicine(file) {
    updateStatus('🔍 Analyzing medication...');

    const formData = new FormData();
    formData.append('image', file);

    try {
        const response = await fetch('/api/detect/medicine', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const error = await response.json();
            updateStatus('✗ ' + (error.error || 'Detection failed'));
            return;
        }

        const data = await response.json();

        if (data.success) {
            displayResult({
                type: 'Medicine',
                result: data.result,
                confidence: data.confidence,
                timestamp: data.timestamp
            });
            updateStatus('✅ Medicine detected successfully');
        } else {
            updateStatus('✗ Detection failed: ' + (data.error || 'Unknown error'));
        }
    } catch (error) {
        console.error('Medicine detection error:', error);
        updateStatus('✗ Network error: ' + error.message);
    }
}

// Detect currency
async function detectCurrency(file) {
    updateStatus('🔍 Analyzing currency...');

    const formData = new FormData();
    formData.append('image', file);

    try {
        const response = await fetch('/api/detect/currency', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const error = await response.json();
            updateStatus('✗ ' + (error.error || 'Detection failed'));
            return;
        }

        const data = await response.json();

        if (data.success) {
            displayResult({
                type: 'Currency',
                result: data.result,
                confidence: data.confidence,
                timestamp: data.timestamp
            });
            updateStatus('✅ Currency detected successfully');
        } else {
            updateStatus('✗ Detection failed: ' + (data.error || 'Unknown error'));
        }
    } catch (error) {
        console.error('Currency detection error:', error);
        updateStatus('✗ Network error: ' + error.message);
    }
}

// Detect objects
async function detectObjects(file) {
    updateStatus('🔍 Detecting objects...');

    const formData = new FormData();
    formData.append('image', file);

    try {
        const response = await fetch('/api/detect/objects', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const error = await response.json();
            updateStatus('✗ ' + (error.error || 'Detection failed'));
            return;
        }

        const data = await response.json();

        if (data.success) {
            const objectsList = data.objects.map(obj => 
                `${obj.object} (${(obj.confidence * 100).toFixed(1)}%)`
            ).join(', ');

            displayResult({
                type: 'Object',
                result: objectsList || data.result,
                confidence: data.confidence,
                timestamp: data.timestamp,
                detections: data.objects
            });
            updateStatus('✅ Objects detected successfully');
        } else {
            updateStatus('✗ Detection failed: ' + (data.error || 'Unknown error'));
        }
    } catch (error) {
        console.error('Object detection error:', error);
        updateStatus('✗ Network error: ' + error.message);
    }
}

// Display result
function displayResult(result) {
    // Skip if this is a duplicate detection from live feed
    if (result.isNewDetection === false && cameraActive) {
        return;  // Don't add duplicate to list during live detection
    }
    
    const resultsList = document.getElementById('resultsList');
    const timestamp = new Date(result.timestamp);
    const icon = result.type === 'Medicine' ? '💊' : result.type === 'Currency' ? '💰' : result.type === 'Person' ? '👤' : '🎯';
    
    const savedBadge = result.isSaved ? '<span class="saved-badge">✓ Saved</span>' : '';

    let resultHTML = `
        <div class="result-item">
            <div class="result-icon">${icon}</div>
            <div class="result-content">
                <h4>${result.result}</h4>
                <p class="result-type">${result.type.toUpperCase()}</p>
                <p class="result-time">${timestamp.toLocaleTimeString()}</p>
    `;
    
    if (result.confidence) {
        resultHTML += `<p class="result-confidence">🎯 ${(result.confidence * 100).toFixed(1)}% confident</p>`;
    }
    
    if (result.persons && result.persons > 0) {
        resultHTML += `<p class="result-persons">👤 ${result.persons} person${result.persons > 1 ? 's' : ''} detected</p>`;
    }
    
    if (savedBadge) {
        resultHTML += `${savedBadge}`;
    }
    
    resultHTML += `
            </div>
        </div>
    `;

    if (resultsList && resultsList.innerHTML.includes('placeholder')) {
        resultsList.innerHTML = resultHTML;
    } else if (resultsList) {
        resultsList.innerHTML = resultHTML + resultsList.innerHTML;
    }
}

// Update status
function updateStatus(text) {
    const statusText = document.getElementById('statusText');
    if (statusText) {
        statusText.textContent = text;
    }
}

// Clear results
function clearResults() {
    const resultsList = document.getElementById('resultsList');
    if (resultsList) {
        resultsList.innerHTML = '<p class="placeholder">No detections yet</p>';
    }
    
    const previewImage = document.getElementById('previewImage');
    if (previewImage) {
        previewImage.src = 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" width="400" height="300"%3E%3Crect fill="%23f0f0f0" width="400" height="300"/%3E%3Ctext x="50%25" y="50%25" font-size="20" fill="%23999" text-anchor="middle" dominant-baseline="middle"%3ECamera Preview%3C/text%3E%3C/svg%3E';
    }
    
    // Stop live detection if active
    if (cameraActive) {
        stopLiveDetection();
    }
    
    updateStatus('Ready');
}
// Clear history from database
async function clearHistory() {
    if (!confirm('Are you sure you want to delete all history records? This cannot be undone.')) {
        return;
    }
    
    try {
        updateStatus('Clearing history...');
        
        const response = await fetch('/api/history/clear', {
            method: 'POST'
        });
        
        const data = await response.json();
        
        if (response.ok) {
            updateStatus('✅ History cleared successfully');
            alert('All history records have been deleted.');
            toggleSettings();  // Close settings modal
        } else {
            updateStatus('✗ Failed to clear history');
            alert('Error: ' + (data.error || 'Failed to clear history'));
        }
    } catch (error) {
        console.error('Clear history error:', error);
        updateStatus('✗ Error: ' + error.message);
        alert('Error clearing history: ' + error.message);
    }
}

// Toggle settings modal
function toggleSettings() {
    const modal = document.getElementById('settingsModal');
    if (modal) {
        modal.style.display = modal.style.display === 'none' || modal.style.display === '' ? 'flex' : 'none';
    }
}

// ==================== Settings Initialization ====================

document.addEventListener('DOMContentLoaded', () => {
    // Initialize settings from localStorage if available
    const savedTts = localStorage.getItem('ttsEnabled');
    const savedConfidence = localStorage.getItem('confidenceThreshold');
    const savedAutoSave = localStorage.getItem('autoSaveDetections');
    const savedOverlay = localStorage.getItem('showDetectionOverlay');
    const savedMode = localStorage.getItem('detectionMode');
    
    if (savedTts !== null) ttsEnabled = savedTts === 'true';
    if (savedConfidence !== null) confidenceThreshold = parseFloat(savedConfidence);
    if (savedAutoSave !== null) autoSaveDetections = savedAutoSave === 'true';
    if (savedOverlay !== null) showDetectionOverlay = savedOverlay === 'true';
    if (savedMode !== null) detectionMode = savedMode;
    
    // Update UI to reflect saved settings
    const ttsToggle = document.getElementById('ttsToggle');
    if (ttsToggle) {
        ttsToggle.checked = ttsEnabled;
        ttsToggle.addEventListener('change', (e) => {
            ttsEnabled = e.target.checked;
            localStorage.setItem('ttsEnabled', ttsEnabled);
            updateStatus(ttsEnabled ? '🔊 Text-to-Speech Enabled' : '🔇 Text-to-Speech Disabled');
        });
    }
    
    const confidenceSlider = document.getElementById('confidenceSlider');
    if (confidenceSlider) {
        confidenceSlider.value = (confidenceThreshold * 100);
        document.getElementById('confidenceValue').textContent = (confidenceThreshold * 100).toFixed(0) + '%';
        
        confidenceSlider.addEventListener('input', (e) => {
            confidenceThreshold = e.target.value / 100;
            document.getElementById('confidenceValue').textContent = e.target.value + '%';
            localStorage.setItem('confidenceThreshold', confidenceThreshold);
        });
    }
    
    const autoSaveToggle = document.getElementById('autoSaveToggle');
    if (autoSaveToggle) {
        autoSaveToggle.checked = autoSaveDetections;
        autoSaveToggle.addEventListener('change', (e) => {
            autoSaveDetections = e.target.checked;
            localStorage.setItem('autoSaveDetections', autoSaveDetections);
            updateStatus(autoSaveDetections ? '💾 Auto-Save Enabled' : '💾 Auto-Save Disabled');
        });
    }
    
    const overlayToggle = document.getElementById('overlayToggle');
    if (overlayToggle) {
        overlayToggle.checked = showDetectionOverlay;
        overlayToggle.addEventListener('change', (e) => {
            showDetectionOverlay = e.target.checked;
            localStorage.setItem('showDetectionOverlay', showDetectionOverlay);
            updateStatus(showDetectionOverlay ? '👁️ Overlay Enabled' : '👁️ Overlay Disabled');
        });
    }
    
    const detectionModeSelect = document.getElementById('detectionMode');
    if (detectionModeSelect) {
        detectionModeSelect.value = detectionMode;
        detectionModeSelect.addEventListener('change', (e) => {
            detectionMode = e.target.value;
            localStorage.setItem('detectionMode', detectionMode);
            updateStatus('🎯 Detection Mode: ' + detectionMode);
        });
    }
    
    // Close modal on outside click
    document.addEventListener('click', (e) => {
        const modal = document.getElementById('settingsModal');
        if (e.target === modal) {
            toggleSettings();
        }
    });
});