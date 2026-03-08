// DETECTIFY - Dashboard Script with Authentication

// Global error catcher to display on screen
window.onerror = function (msg, url, lineNo, columnNo, error) {
    const logArea = document.getElementById('debug-log');
    if (logArea) {
        logArea.innerHTML += `<div style="color:red">ERROR: ${msg} (Line: ${lineNo})</div>`;
    }
    return false;
};

// Check authentication on load
window.addEventListener('DOMContentLoaded', async () => {
    const logArea = document.getElementById('debug-log');
    if (logArea) logArea.innerHTML += '<div>DOM Loaded, checking auth...</div>';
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
    // document.getElementById('cameraInput').addEventListener('change', handleImageCapture); // Replaced with live feed

    // Unified live feed listener
    document.getElementById('liveFeedBtn').addEventListener('click', startLiveDetection);
}

// Global state for camera
let cameraActive = false;
let detectionFrameInterval = null;
let previewUpdateInterval = null;
let lastSpokenDetection = null;
let lastDisplayedDetections = {};  // Track last detection to avoid duplicates
let speechSynthesis = window.speechSynthesis;  // Web Speech API
let isDetecting = false; // Prevent concurrent detection requests

// Settings
let ttsEnabled = true;
let confidenceThreshold = 0.50;
let autoSaveDetections = true;
let showDetectionOverlay = true;
let detectionMode = 'all';  // all, objects, persons

// Activate medicine detection mode
async function activateMedicineMode() {
    const logArea = document.getElementById('debug-log');
    if (logArea) logArea.innerHTML += '<div>Medicine button clicked.</div>';
    window.currentMode = 'medicine';
    updateStatus('Medicine Mode - Starting Live Camera...');
    if (!cameraActive) {
        await startLiveDetection();
    }
}

// Activate currency detection mode
async function activateCurrencyMode() {
    window.currentMode = 'currency';
    updateStatus('Currency Mode - Starting Live Camera...');
    if (!cameraActive) {
        await startLiveDetection();
    }
}

// Activate object detection mode
async function activateObjectMode() {
    window.currentMode = 'object';
    updateStatus('Object Detection Mode - Starting Live Camera...');
    if (!cameraActive) {
        await startLiveDetection();
    }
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
    const logArea = document.getElementById('debug-log');
    if (logArea) logArea.innerHTML += `<div>startLiveDetection called! cameraActive=${cameraActive}</div>`;

    if (cameraActive) {
        if (logArea) logArea.innerHTML += '<div>Stopping existing camera first...</div>';
        // Stop camera
        await stopLiveDetection();
    }

    // Start camera
    try {
        if (logArea) logArea.innerHTML += '<div>Checking media devices...</div>';
        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
            if (logArea) logArea.innerHTML += '<div style="color:red">media devices undefined!</div>';
            updateStatus('✗ Camera API not available (requires HTTPS or localhost)');
            alert('Camera access is not available in this browser. This usually happens if you are not accessing the site securely via HTTPS or localhost.');
            return;
        }

        const video = document.getElementById('cameraVideo');
        if (logArea) logArea.innerHTML += '<div>Requesting UserMedia...</div>';

        // Request camera access - using basic { video: true } to eliminate 
        // any potential facingMode constraint bugs on Windows laptops
        const stream = await navigator.mediaDevices.getUserMedia({
            video: true
        });
        if (logArea) logArea.innerHTML += '<div style="color:green">UserMedia SUCCESS!</div>';

        video.srcObject = stream;
        video.style.display = 'block';
        document.getElementById('previewImage').style.display = 'none';

        cameraActive = true;

        // Update button text
        updateLiveFeedButton();
        updateStatus('🎥 Live Feed Active - Continuous Detection Running');

        // Start detection on frames
        video.onloadedmetadata = () => {
            video.play().catch(e => {
                console.error("Autoplay failed:", e);
                updateStatus('⚠ Click the video to start playback');
            });
            startFrameDetection();
        };

    } catch (error) {
        console.error('Camera error:', error);
        updateStatus('✗ Camera access denied: ' + error.message);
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

    // Stop preview loop
    if (previewUpdateInterval) {
        clearInterval(previewUpdateInterval);
        previewUpdateInterval = null;
    }

    // Stop video stream
    const video = document.getElementById('cameraVideo');
    if (video.srcObject) {
        // Stop all tracks (video and audio)
        const tracks = video.srcObject.getTracks();
        tracks.forEach(track => track.stop());
        video.srcObject = null; // Explicitly remove the object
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

    // Show continuous preview and detect continuously
    previewUpdateInterval = setInterval(() => {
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

    // Perform continuous detection every 1 second
    detectionFrameInterval = setInterval(() => {
        if (cameraActive && !isDetecting) {
            captureSnapshotFromLive();
        }
    }, 1000);
}

// Capture snapshot from live feed and perform detection
async function captureSnapshotFromLive() {
    if (!cameraActive || isDetecting) return;
    isDetecting = true;

    const video = document.getElementById('cameraVideo');
    const canvas = document.getElementById('canvasPreview');
    const ctx = canvas.getContext('2d');

    try {
        // Draw current frame to canvas
        ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

        updateStatus('⚡ Processing real-time feed...');

        // Convert canvas to blob for detection
        canvas.toBlob(async (blob) => {
            if (!blob) {
                isDetecting = false;
                return;
            }

            const formData = new FormData();

            // Route to correct endpoint based on mode
            let endpoint = '/api/camera/frame';
            if (window.currentMode === 'medicine') {
                endpoint = '/api/detect/medicine';
                formData.append('image', blob, 'snapshot.jpg');
            } else if (window.currentMode === 'currency') {
                endpoint = '/api/detect/currency';
                formData.append('image', blob, 'snapshot.jpg');
            } else if (window.currentMode === 'object') {
                endpoint = '/api/detect/objects';
                formData.append('image', blob, 'snapshot.jpg');
            } else {
                formData.append('frame', blob, 'snapshot.jpg');
                formData.append('type', 'unified');
                formData.append('save', autoSaveDetections ? 'true' : 'false');
            }

            try {
                const response = await fetch(endpoint, {
                    method: 'POST',
                    body: formData
                });

                if (response.ok) {
                    const data = await response.json();

                    if (data.success) {
                        updateStatus('✅ ' + data.result);

                        // Parse response based on endpoint
                        let detectedObjects = [];
                        let detectedPersons = 0;
                        if (window.currentMode === 'object' && data.objects) {
                            detectedObjects = data.objects;
                        } else if (window.currentMode === 'all' || !window.currentMode) {
                            detectedObjects = data.objects || [];
                            detectedPersons = data.persons || 0;
                        }

                        // Display detection results
                        displayResult({
                            type: data.source || data.detection_type || 'Detection',
                            result: data.result,
                            confidence: data.confidence,
                            timestamp: data.timestamp,
                            objects: detectedObjects,
                            persons: detectedPersons,
                            isSaved: autoSaveDetections,
                            isNewDetection: true
                        });

                        // Speak the result
                        if (ttsEnabled && data.should_speak !== false) {
                            speakDetection(data.result);
                        }
                    } else {
                        updateStatus('⚡ Monitoring... (' + (data.result || 'No objects') + ')');
                    }
                }
            } catch (error) {
                console.error('Detection error:', error);
            } finally {
                isDetecting = false;
            }
        }, 'image/jpeg', 0.8);  // 80% quality for faster real-time processing

    } catch (error) {
        console.error('Snapshot capture error:', error);
        isDetecting = false;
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