// DETECTIFY - Location Map & Tracking

let map;
let userMarker;
let locationTrackingActive = false;
let currentRole = 'senior';
let locationWatchId;
let safeZoneCircles = [];
let zoneMapPreview;
let selectedZoneCoords = null;
let currentLocation = null;

// ==================== Initialization ====================

window.addEventListener('DOMContentLoaded', async () => {
    await checkAuth();
    initializeMap();
    loadUserData();
    setupEventListeners();
    setupSearch();
});

async function checkAuth() {
    try {
        const response = await fetch('/api/auth/check');
        const data = await response.json();

        if (!data.authenticated) {
            window.location.href = '/helper-login';
            return;
        }

        currentRole = 'helper';  // Always helper in this app
        document.getElementById('userName').textContent = data.user.username;
        
        const roleBadge = document.getElementById('userRole');
        roleBadge.textContent = '👨‍⚕️ Helper';
        roleBadge.className = 'role-badge helper';
        document.getElementById('helperControls').style.display = 'block';
    } catch (error) {
        console.error('Auth check failed:', error);
        window.location.href = '/helper-login';
    }
}

function initializeMap() {
    // Initialize map centered on world
    map = L.map('map').setView([20, 0], 2);
    
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 19
    }).addTo(map);
}

async function loadUserData() {
    // Always load helper data in this app
    await loadHelperData();
}

async function loadSeniorData() {
    try {
        // Get current location
        const locationResponse = await fetch('/api/location/current');
        if (locationResponse.ok) {
            const data = await locationResponse.json();
            currentLocation = data.location;
            displayLocation(data.location);
            map.setView([data.location.latitude, data.location.longitude], 15);
        }

        // Load safe zones (view only for seniors)
        const zonesResponse = await fetch('/api/safe-zone/list');
        if (zonesResponse.ok) {
            const data = await zonesResponse.json();
            displaySafeZones(data.zones);
        }
    } catch (error) {
        console.error('Error loading data:', error);
    }
}

async function loadHelperData() {
    try {
        // Load safe zones for management
        const zonesResponse = await fetch('/api/safe-zone/list');
        if (zonesResponse.ok) {
            const data = await zonesResponse.json();
            displaySafeZones(data.zones);
        }

        // Load assigned seniors
        const response = await fetch('/api/helper/seniors');
        if (response.ok) {
            const data = await response.json();
            displayAssignedSeniors(data.seniors);
        }
    } catch (error) {
        console.error('Error loading data:', error);
    }
}

// ==================== Location Tracking ====================

function startLocationTracking() {
    updateStatus('📍 Starting location tracking...');
    
    if (!navigator.geolocation) {
        updateStatus('✗ Geolocation not supported');
        alert('Your browser does not support geolocation');
        return;
    }

    locationTrackingActive = true;

    // Get initial location
    navigator.geolocation.getCurrentPosition(
        (position) => {
            updateLocation(position.coords);
            // Continuous tracking
            locationWatchId = navigator.geolocation.watchPosition(
                (position) => {
                    updateLocation(position.coords);
                },
                (error) => {
                    console.error('Geolocation error:', error);
                    updateStatus('✗ Location error: ' + error.message);
                },
                {
                    enableHighAccuracy: true,
                    maximumAge: 0,
                    timeout: 5000
                }
            );
            updateStatus('✅ Location tracking active');
        },
        (error) => {
            console.error('Geolocation error:', error);
            updateStatus('✗ Location permission denied');
        }
    );
}

function stopLocationTracking() {
    if (locationWatchId) {
        navigator.geolocation.clearWatch(locationWatchId);
        locationWatchId = null;
    }
    locationTrackingActive = false;
    updateStatus('📍 Location tracking stopped');
}

async function updateLocation(coords) {
    try {
        const response = await fetch('/api/location/update', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                latitude: coords.latitude,
                longitude: coords.longitude,
                accuracy: coords.accuracy,
                address: '' // Can be populated with reverse geocoding
            })
        });

        if (response.ok) {
            const data = await response.json();
            displayLocation(data.location);
            
            // Update map
            if (!userMarker) {
                userMarker = L.circleMarker([coords.latitude, coords.longitude], {
                    radius: 10,
                    fillColor: '#2563eb',
                    color: '#1e40af',
                    weight: 2,
                    opacity: 1,
                    fillOpacity: 0.8
                }).addTo(map).bindPopup('Your Location');
            } else {
                userMarker.setLatLng([coords.latitude, coords.longitude]);
            }

            map.setView([coords.latitude, coords.longitude], 15);
        }
    } catch (error) {
        console.error('Location update error:', error);
    }
}

function displayLocation(location) {
    const info = document.getElementById('locationInfo');
    info.innerHTML = `
        <div class="location-item">
            <p><strong>📍 Latitude:</strong> ${location.latitude.toFixed(6)}</p>
            <p><strong>📍 Longitude:</strong> ${location.longitude.toFixed(6)}</p>
            <p><strong>🎯 Accuracy:</strong> ±${Math.round(location.accuracy)} meters</p>
            <p><strong>⏰ Last Update:</strong> ${new Date(location.timestamp).toLocaleTimeString()}</p>
            ${location.address ? `<p><strong>🏠 Address:</strong> ${location.address}</p>` : ''}
        </div>
    `;
}

// ==================== Safe Zone Management ====================

function addHomeZone() {
    document.getElementById('zoneModalTitle').textContent = 'Set Home Location';
    openZoneModal('home');
}

function addSafeZone() {
    document.getElementById('zoneModalTitle').textContent = 'Add Safe Zone';
    openZoneModal('safe');
}

function openZoneModal(type) {
    window.currentZoneType = type;
    document.getElementById('zoneModal').style.display = 'flex';
    
    // Initialize preview map
    setTimeout(() => {
        if (!zoneMapPreview) {
            zoneMapPreview = L.map('zoneMapPreview').setView([20, 0], 2);
            L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
                attribution: '© OpenStreetMap',
                maxZoom: 19
            }).addTo(zoneMapPreview);

            zoneMapPreview.on('click', (e) => {
                selectedZoneCoords = e.latlng;
                // Clear previous markers
                zoneMapPreview.eachLayer(layer => {
                    if (layer instanceof L.CircleMarker) {
                        zoneMapPreview.removeLayer(layer);
                    }
                });
                L.circleMarker([e.latlng.lat, e.latlng.lng], {
                    radius: 8,
                    fillColor: '#10b981',
                    color: '#059669',
                    weight: 2
                }).addTo(zoneMapPreview);
            });
        }
        
        // Auto navigate to current location if available
        if (currentLocation) {
            zoneMapPreview.setView([currentLocation.latitude, currentLocation.longitude], 15);
            selectedZoneCoords = L.latLng(currentLocation.latitude, currentLocation.longitude);
            L.circleMarker([currentLocation.latitude, currentLocation.longitude], {
                radius: 8,
                fillColor: '#10b981',
                color: '#059669',
                weight: 2
            }).addTo(zoneMapPreview);
        }
    }, 100);
}

function closeZoneModal() {
    document.getElementById('zoneModal').style.display = 'none';
    selectedZoneCoords = null;
}

async function saveZone() {
    if (!selectedZoneCoords) {
        alert('Please click on the map to select zone location');
        return;
    }

    const zoneName = document.getElementById('zoneName').value;
    const radius = parseFloat(document.getElementById('zoneRadius').value);

    if (!zoneName) {
        alert('Please enter a zone name');
        return;
    }

    try {
        const response = await fetch('/api/safe-zone/create', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                zone_type: window.currentZoneType,
                latitude: selectedZoneCoords.lat,
                longitude: selectedZoneCoords.lng,
                radius_meters: radius,
                name: zoneName
            })
        });

        if (response.ok) {
            const data = await response.json();
            updateStatus('✅ Zone saved successfully');
            closeZoneModal();
            document.getElementById('zoneName').value = '';
            document.getElementById('zoneRadius').value = '500';
            loadSeniorData();
        } else {
            alert('Failed to save zone');
        }
    } catch (error) {
        console.error('Save zone error:', error);
        alert('Error: ' + error.message);
    }
}

function displaySafeZones(zones) {
    // Clear existing circles
    safeZoneCircles.forEach(circle => map.removeLayer(circle));
    safeZoneCircles = [];

    const zonesList = document.getElementById('zonesList');
    
    if (zones.length === 0) {
        zonesList.innerHTML = '<p class="placeholder">No safe zones configured</p>';
        return;
    }

    zonesList.innerHTML = zones.map(zone => `
        <div class="zone-item">
            <div class="zone-info">
                <h5>${zone.name || zone.zone_type}</h5>
                <p>📍 ${zone.latitude.toFixed(4)}, ${zone.longitude.toFixed(4)}</p>
                <p>🎯 Radius: ${zone.radius_meters} meters</p>
            </div>
            <div class="zone-actions">
                <button class="btn-small btn-danger" onclick="deleteZone(${zone.id})">Delete</button>
            </div>
        </div>
    `).join('');

    // Draw zones on map
    zones.forEach(zone => {
        const color = zone.zone_type === 'home' ? '#10b981' : '#f59e0b';
        const circle = L.circle([zone.latitude, zone.longitude], {
            radius: zone.radius_meters,
            color: color,
            weight: 2,
            opacity: 0.6,
            fillOpacity: 0.2
        }).addTo(map).bindPopup(`<strong>${zone.name || zone.zone_type}</strong><br>Radius: ${zone.radius_meters}m`);
        
        safeZoneCircles.push(circle);
    });
}

async function deleteZone(zoneId) {
    if (!confirm('Delete this safe zone?')) return;

    try {
        await fetch(`/api/safe-zone/delete/${zoneId}`, { method: 'DELETE' });
        updateStatus('✅ Zone deleted');
        loadSeniorData();
    } catch (error) {
        alert('Error deleting zone: ' + error.message);
    }
}

// ==================== Helper Interface ====================

function displayAssignedSeniors(seniors) {
    const container = document.getElementById('seniorsList');
    
    if (seniors.length === 0) {
        container.innerHTML = '<p class="placeholder">No seniors assigned yet</p>';
        return;
    }

    container.innerHTML = seniors.map(item => `
        <div class="senior-card">
            <div class="senior-info">
                <h4>${item.senior.username}</h4>
                <p>📞 ${item.senior.phone || 'No phone'}</p>
                <p>👨 Age: ${item.senior.age || 'Not specified'}</p>
                <p>🔗 ${item.assignment.relationship}</p>
            </div>
            <div class="location-info">
                ${item.latest_location ? `
                    <p><strong>📍 Location:</strong></p>
                    <p>Lat: ${item.latest_location.latitude.toFixed(4)}</p>
                    <p>Lon: ${item.latest_location.longitude.toFixed(4)}</p>
                    <p>⏰ ${new Date(item.latest_location.timestamp).toLocaleString()}</p>
                ` : '<p>📍 No location data</p>'}
            </div>
            <button class="btn btn-info" onclick="viewSeniorMap('${item.senior.id}')">
                View on Map
            </button>
        </div>
    `).join('');
}

function viewSeniorMap(seniorId) {
    // Load senior's location and safe zones on the map
    fetch(`/api/location/current?senior_id=${seniorId}`)
        .then(r => r.json())
        .then(data => {
            if (data.location) {
                map.setView([data.location.latitude, data.location.longitude], 15);
                displayLocation(data.location);
            }
        });

    fetch(`/api/safe-zone/list?senior_id=${seniorId}`)
        .then(r => r.json())
        .then(data => {
            displaySafeZones(data.zones);
        });
}

// ==================== Medicine Management ====================

function openMedicineManager() {
    loadMedicines();
    document.getElementById('medicineModal').style.display = 'flex';
}

function closeMedicineModal() {
    document.getElementById('medicineModal').style.display = 'none';
}

function openAddMedicine() {
    document.getElementById('addMedicineModal').style.display = 'flex';
}

function closeAddMedicine() {
    document.getElementById('addMedicineModal').style.display = 'none';
    document.getElementById('medicineForm').reset();
}

async function loadMedicines() {
    try {
        const response = await fetch('/api/medicine/list');
        if (response.ok) {
            const data = await response.json();
            displayMedicines(data.reminders);
        }
    } catch (error) {
        console.error('Error loading medicines:', error);
    }
}

function displayMedicines(reminders) {
    const container = document.getElementById('medicineListFull');
    
    if (reminders.length === 0) {
        container.innerHTML = '<p class="placeholder">No medicines configured</p>';
        return;
    }

    container.innerHTML = reminders.map(med => `
        <div class="medicine-item">
            <div class="medicine-info">
                <h4>💊 ${med.medicine_name}</h4>
                <p>📝 Dosage: ${med.dosage}</p>
                <p>⏰ Frequency: ${med.frequency}</p>
                <p>🕐 Times: ${med.time_slots.join(', ') || 'As needed'}</p>
                ${med.description ? `<p>📌 ${med.description}</p>` : ''}
            </div>
            <button class="btn-small btn-danger" onclick="deleteMedicine(${med.id})">Delete</button>
        </div>
    `).join('');
}

async function saveMedicine() {
    const medicineName = document.getElementById('medicineName').value;
    const medicineDosage = document.getElementById('medicineDosage').value;
    const medicineFrequency = document.getElementById('medicineFrequency').value;
    const medicineTimes = document.getElementById('medicineTimes').value;
    const medicineDescription = document.getElementById('medicineDescription').value;

    if (!medicineName || !medicineFrequency) {
        alert('Please fill in required fields');
        return;
    }

    try {
        const timeSlots = medicineTimes ? medicineTimes.split(',').map(t => t.trim()) : [];
        
        const response = await fetch('/api/medicine/add', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                medicine_name: medicineName,
                dosage: medicineDosage,
                frequency: medicineFrequency,
                time_slots: timeSlots,
                description: medicineDescription
            })
        });

        if (response.ok) {
            updateStatus('✅ Medicine reminder added');
            closeAddMedicine();
            loadMedicines();
        } else {
            alert('Failed to save medicine');
        }
    } catch (error) {
        alert('Error: ' + error.message);
    }
}

async function deleteMedicine(reminderId) {
    if (!confirm('Delete this medicine reminder?')) return;

    try {
        const response = await fetch(`/api/medicine/delete/${reminderId}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            updateStatus('✅ Medicine deleted');
            loadMedicines();
        }
    } catch (error) {
        alert('Error: ' + error.message);
    }
}

// ==================== Utility Functions ====================

function updateStatus(message) {
    const statusText = document.getElementById('statusText');
    if (statusText) {
        statusText.textContent = message;
    }
}

function setupEventListeners() {
    // Close modals on outside click
    document.addEventListener('click', (e) => {
        const zoneModal = document.getElementById('zoneModal');
        const medicineModal = document.getElementById('medicineModal');
        const addMedicineModal = document.getElementById('addMedicineModal');
        
        if (e.target === zoneModal) closeZoneModal();
        if (e.target === medicineModal) closeMedicineModal();
        if (e.target === addMedicineModal) closeAddMedicine();
    });
}

// ==================== Location Search ====================

function setupSearch() {
    const searchInput = document.getElementById('searchInput');
    if (!searchInput) return;

    searchInput.addEventListener('input', debounce(async (e) => {
        const query = e.target.value.trim();
        if (query.length < 3) {
            document.getElementById('searchResults').style.display = 'none';
            return;
        }

        try {
            const results = await geocodeLocation(query);
            displaySearchResults(results);
        } catch (error) {
            console.error('Search error:', error);
        }
    }, 500));
}

function debounce(func, delay) {
    let timeoutId;
    return function (...args) {
        clearTimeout(timeoutId);
        timeoutId = setTimeout(() => func(...args), delay);
    };
}

async function geocodeLocation(query) {
    try {
        const response = await fetch(
            `https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(query)}`
        );
        return await response.json();
    } catch (error) {
        console.error('Geocoding error:', error);
        return [];
    }
}

function displaySearchResults(results) {
    const resultsDiv = document.getElementById('searchResults');
    
    if (results.length === 0) {
        resultsDiv.innerHTML = '<div class="search-result-item">No results found</div>';
        resultsDiv.style.display = 'block';
        return;
    }

    resultsDiv.innerHTML = results.map(result => `
        <div class="search-result-item" onclick="selectSearchLocation(${result.lat}, ${result.lon}, '${result.display_name}')">
            <strong>${result.name || result.display_name.split(',')[0]}</strong>
            <div style="font-size: 12px; color: #666; margin-top: 3px;">${result.display_name}</div>
        </div>
    `).join('');
    
    resultsDiv.style.display = 'block';
}

function selectSearchLocation(lat, lon, name) {
    // Navigate map to selected location
    map.setView([lat, lon], 15);
    
    // If zone modal is open, set it as zone location
    if (document.getElementById('zoneModal').style.display === 'flex' && zoneMapPreview) {
        zoneMapPreview.setView([lat, lon], 15);
        selectedZoneCoords = L.latLng(lat, lon);
        
        // Clear previous markers
        zoneMapPreview.eachLayer(layer => {
            if (layer instanceof L.CircleMarker) {
                zoneMapPreview.removeLayer(layer);
            }
        });
        
        // Add new marker
        L.circleMarker([lat, lon], {
            radius: 8,
            fillColor: '#10b981',
            color: '#059669',
            weight: 2
        }).addTo(zoneMapPreview);
    }
    
    // Hide search results
    document.getElementById('searchResults').style.display = 'none';
    document.getElementById('searchInput').value = '';
}
