# DETECTIFY - Live Feed & Settings Quick Start

## 🎥 Live Feed with Snapshot Detection

### How to Use:
1. **Start Live Feed**
   - Click the "Live Feed" button (now positioned after Objects detection)
   - Camera permission prompt will appear - click "Allow"
   - Live video preview will display

2. **Capture Snapshot**
   - Click anywhere on the video preview to capture a snapshot
   - Status updates to "📸 Snapshot captured - Processing..."
   - Detection runs on the captured frame

3. **View Results**
   - Detection results appear in the "Detection Results" panel
   - Shows object names, confidence percentages, and timestamp
   - Badge "✓ Saved" appears if auto-save is enabled

4. **Stop Live Feed**
   - Click "Stop Live Feed" button to close camera
   - Video stops and preview image returns

---

## ⚙️ Settings Tab (Now Functional!)

### How to Access:
- Click the "Settings" button (positioned after Live Feed)
- Settings modal opens with all available options

### Available Settings:

#### 1. 🔊 Text-to-Speech (TTS)
- **Toggle:** On/Off
- **Purpose:** Enable voice feedback for detections
- **Default:** Enabled
- **Storage:** Saved to browser

#### 2. 🎯 Confidence Threshold
- **Slider:** 0% to 100%
- **Purpose:** Minimum confidence level to accept detections
- **Default:** 50%
- **Example:** Set to 80% to only show high-confidence detections

#### 3. 💾 Auto-Save Detections
- **Toggle:** On/Off
- **Purpose:** Automatically save detection results to history
- **Default:** Enabled
- **When Disabled:** Results show but aren't saved to database

#### 4. 👁️ Show Detection Overlay
- **Toggle:** On/Off
- **Purpose:** Display detection info on live feed
- **Default:** Enabled

#### 5. 🎨 Detection Mode
- **Options:**
  - All Objects & Persons (default)
  - Objects Only
  - Persons Only
- **Purpose:** Filter what types of objects to detect

### Action Buttons:

#### Clear Results
- Clears current session detections
- Resets detection results panel
- Doesn't affect saved history

#### Clear History
- ⚠️ **PERMANENT** - Deletes all historical detections
- Shows confirmation dialog
- Cannot be undone
- Requires user confirmation

---

## 🔄 Live Feed + Settings Workflow

### Optimal Workflow:
```
1. Open app → Configure Settings
2. Start Live Feed
3. Click video to capture snapshot
4. View detection results
5. Results auto-save (if enabled)
6. Stop Live Feed when done
7. Check History page for all detections
```

### Use Case Examples:

**High-Accuracy Detection:**
- Set Confidence Threshold to 75%+
- Enable TTS for voice feedback
- Enable Auto-Save
- Use Live Feed for quick scanning

**Bulk Detection:**
- Set Detection Mode to "Objects Only"
- Enable Auto-Save
- Multiple snapshots in one session
- Check History for results

**Silent Mode:**
- Disable TTS
- Disable Detection Overlay
- Enable Auto-Save
- Good for office/library environments

---

## 💾 Data Persistence

### Browser Settings:
All settings are stored in browser's localStorage
- Persists across browser sessions
- No account sync
- Local to your device only

### Detection History:
- Saved to database (if auto-save enabled)
- Accessible from History page
- Can be cleared from Settings
- Includes images and metadata

---

## 🚀 Tips & Tricks

### For Better Detection:
✓ Ensure good lighting
✓ Keep objects in frame center
✓ Use appropriate confidence threshold
✓ Ensure camera has focus on object

### Mobile Usage:
✓ Allow camera permissions when prompted
✓ Tap video to capture snapshot (no hover needed)
✓ Settings work on mobile too
✓ Use landscape mode for better preview

### Performance:
✓ Live feed is lightweight (preview only)
✓ Detection runs on demand (snapshot-based)
✓ No continuous processing
✓ Settings applied instantly

---

## 🔧 Troubleshooting

### Camera Not Working?
- Check browser camera permissions
- Try another browser
- Restart the app
- Grant permission when prompted

### Settings Not Saving?
- Check if localStorage is enabled
- Clear browser cache and try again
- Settings auto-save to browser

### Detections Not Saving?
- Ensure "Auto-Save Detections" is enabled in settings
- Check that you're logged in
- History page should show saved items

### TTS Not Working?
- Check browser speaker volume
- Ensure TTS is enabled in settings
- Some browsers require user interaction first
- Try clicking a button before using TTS

---

## 📊 Detection Results Display

Each detection shows:
- **Icon:** Type indicator (💊 medicine, 💰 currency, 🎯 objects)
- **Result:** Object names and details
- **Type:** Detection category
- **Time:** When detection occurred
- **Confidence:** Percentage accuracy
- **Saved Badge:** ✓ Saved (if stored to history)
- **Persons Count:** If people detected (👤 X persons)

---

## 🎯 Button Position Reference

**Control Panel Order (Top to Bottom):**
1. 💊 Medicine
2. 💰 Currency  
3. 🎯 Objects
4. 📹 Live Feed ← Click to capture snapshots
5. ⚙️ Settings ← Configure all options

---

## 📱 Responsive Design

### Desktop:
- Full settings modal
- Large video preview
- Comfortable interaction

### Mobile/Tablet:
- Optimized touch interface
- Vertical scrolling for settings
- Tap to capture snapshot
- Auto-responsive layout

---

**Last Updated:** January 6, 2026
**Version:** 2.0 (Live Feed & Settings)
