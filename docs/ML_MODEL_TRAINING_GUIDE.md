# DETECTIFY - Custom ML Model Training Guide

## Overview
This guide explains how to train and integrate custom ML models for medication and currency recognition.

## Architecture

### Medication Recognition Model
- **Type**: Convolutional Neural Network (CNN)
- **Input Size**: 224x224 RGB images
- **Classes**: 8 medication types
  - Aspirin 500mg (Round)
  - Paracetamol 650mg (Hexagonal)
  - Ibuprofen 200mg (Rectangular)
  - Amoxicillin 500mg (Orange Capsule)
  - Omeprazole 20mg (Blue Capsule)
  - Vitamin D 1000IU (Yellow Round)
  - Metformin 500mg (Oval)
  - Lisinopril 5mg (Pink Round)

**Model Architecture:**
```
Conv2D(32) → BN → Conv2D(32) → MaxPool → Dropout
Conv2D(64) → BN → Conv2D(64) → MaxPool → Dropout
Conv2D(128) → BN → Conv2D(128) → MaxPool → Dropout
Conv2D(256) → BN → Conv2D(256) → MaxPool → Dropout
Flatten → Dense(512) → BN → Dropout
Dense(256) → BN → Dropout
Dense(8) → Softmax
```

### Currency Recognition Model
- **Type**: Convolutional Neural Network (CNN)
- **Input Size**: 224x224 RGB images
- **Classes**: 5 Indian Rupee denominations
  - ₹50 (Purple)
  - ₹100 (Light Green)
  - ₹200 (Yellow)
  - ₹500 (Green)
  - ₹2000 (Red)

**Model Architecture:**
```
Conv2D(32) → BN → Conv2D(32) → MaxPool → Dropout
Conv2D(64) → BN → Conv2D(64) → MaxPool → Dropout
Conv2D(128) → BN → Conv2D(128) → MaxPool → Dropout
Flatten → Dense(256) → BN → Dropout
Dense(5) → Softmax
```

## Quick Start

### Step 1: Install Requirements
```bash
pip install tensorflow tensorflow-gpu scikit-learn
```

### Step 2: Train Models
```bash
cd c:\Users\KRRISH\OneDrive\Desktop\detectify-app
python train_ml_models.py
```

**Expected Output:**
```
======================================================================
DETECTIFY - CUSTOM ML MODEL TRAINING
======================================================================

[1/2] Training Medication Recognition Model...
Creating sample medication training data...
✓ Created sample training data for 8 medication classes
✓ Model built with 8 medication classes
✓ Loaded 120 medication images
Training on 96 samples...
Epoch 1/15
[training progress...]
✓ Model saved to models/medication_model.h5
✓ Classes saved to models/medication_classes.json

[2/2] Training Currency Recognition Model...
...
```

**Generated Files:**
- `models/medication_model.h5` - Trained medication model
- `models/medication_classes.json` - Medication class definitions
- `models/currency_model.h5` - Trained currency model
- `models/currency_classes.json` - Currency class definitions
- `training_data/medication/` - Training images
- `training_data/currency/` - Training images

### Step 3: Integrate Into App
The `ml_predictor.py` module provides two classes:
- `MedicationPredictor` - For medication recognition
- `CurrencyPredictor` - For currency recognition

**Example Usage:**
```python
from ml_predictor import get_medication_predictor, get_currency_predictor

# Initialize predictors
med_predictor = get_medication_predictor()
curr_predictor = get_currency_predictor()

# Predict from image bytes
result = med_predictor.predict(image_bytes)
# Returns: {'success': True, 'medication': '...', 'dosage': '...', 'confidence': 0.95}

result = curr_predictor.predict(image_bytes)
# Returns: {'success': True, 'denomination': 500, 'symbol': '₹500', 'confidence': 0.92}
```

## Training with Your Own Data

### Directory Structure
```
training_data/
├── medication/
│   ├── class_0/      # Aspirin 500mg
│   │   ├── image_1.jpg
│   │   ├── image_2.jpg
│   │   └── ...
│   ├── class_1/      # Paracetamol 650mg
│   └── ...
└── currency/
    ├── class_0/      # ₹50
    │   ├── image_1.jpg
    │   └── ...
    ├── class_1/      # ₹100
    └── ...
```

### Steps to Add Your Data
1. Create the directory structure above
2. Place images in respective class folders
3. Run: `python train_ml_models.py`
4. Models will automatically train on your data

## Model Performance

### Training Parameters
- **Optimizer**: Adam (learning rate: 0.001)
- **Loss Function**: Categorical Crossentropy
- **Batch Size**: 32
- **Epochs**: 20 (adjustable)
- **Data Split**: 80% train, 20% validation
- **Augmentation**: Rotation, zoom, brightness, horizontal flip

### Expected Accuracy
- **Medication Model**: 85-95% (with real training data)
- **Currency Model**: 90-98% (with real training data)

## Hyperparameter Tuning

Edit `train_ml_models.py` to adjust:
```python
# Change training parameters
med_trainer.train(epochs=30, batch_size=16)  # Smaller batch, more epochs
curr_trainer.train(epochs=25, batch_size=16)

# Adjust prediction confidence threshold
result = med_predictor.predict(image, confidence_threshold=0.7)
```

## Integration with app_auth.py

Replace the current detection functions with ML models:

```python
from ml_predictor import get_medication_predictor, get_currency_predictor

@app.route('/api/detect/medicine', methods=['POST'])
def detect_medicine():
    # Get image from request
    file = request.files['image']
    image_data = file.read()
    
    # Use ML model
    predictor = get_medication_predictor()
    result = predictor.predict(image_data)
    
    if result and result['success']:
        return jsonify({
            'success': True,
            'result': result['result'],
            'confidence': result['confidence'],
            'timestamp': datetime.now().isoformat()
        })
```

## Troubleshooting

### Issue: "Model not found"
**Solution**: Run `python train_ml_models.py` first to train the models

### Issue: "Low accuracy"
**Solution**: 
- Add more training images
- Use transfer learning (add `include_top=False` to use pre-trained weights)
- Increase epochs
- Adjust augmentation parameters

### Issue: "Out of memory"
**Solution**:
- Reduce batch size
- Use fewer training images
- Reduce image size to 128x128

### Issue: "Slow prediction"
**Solution**:
- Use GPU (TensorFlow GPU)
- Reduce model size
- Use quantization

## Advanced: Transfer Learning

Replace model building with pre-trained model:

```python
# In MedicationModelTrainer
def build_model(self, input_shape=(224, 224, 3)):
    base_model = keras.applications.MobileNetV2(
        input_shape=input_shape,
        include_top=False,
        weights='imagenet'
    )
    base_model.trainable = False
    
    model = models.Sequential([
        base_model,
        layers.GlobalAveragePooling2D(),
        layers.Dense(256, activation='relu'),
        layers.Dropout(0.5),
        layers.Dense(8, activation='softmax')
    ])
    
    return model
```

## File Locations
- **Training Script**: `train_ml_models.py`
- **Predictor Module**: `ml_predictor.py`
- **Trained Models**: `models/`
- **Training Data**: `training_data/`

## Next Steps
1. ✅ Train models with synthetic data
2. 📸 Collect real-world images
3. 🔄 Retrain models with your data
4. 📊 Monitor accuracy metrics
5. 🚀 Deploy to production

## Support
For issues or improvements:
- Check model accuracy metrics
- Increase training data
- Adjust learning rate
- Use data augmentation techniques
