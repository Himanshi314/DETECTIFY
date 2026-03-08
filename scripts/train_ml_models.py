#!/usr/bin/env python3
"""
DETECTIFY - ML Model Training Script
Train custom CNN models for Medication and Currency Recognition
"""

import os
import json
import numpy as np
import cv2
from pathlib import Path
from datetime import datetime
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from sklearn.model_selection import train_test_split
import pickle

class MedicationModelTrainer:
    """Train CNN model for medication recognition"""
    
    def __init__(self):
        self.model_path = 'models/medication_model.h5'
        self.classes_path = 'models/medication_classes.json'
        self.model = None
        
        # Define medication classes
        self.medication_classes = {
            0: {'name': 'Aspirin 500mg', 'shape': 'round', 'color': 'white', 'dosage': 'Take 1-2 tablets every 4-6 hours'},
            1: {'name': 'Paracetamol 650mg', 'shape': 'hexagonal', 'color': 'white', 'dosage': 'Take 1 tablet every 6-8 hours'},
            2: {'name': 'Ibuprofen 200mg', 'shape': 'rectangular', 'color': 'white', 'dosage': 'Take 1-2 tablets every 4-6 hours with food'},
            3: {'name': 'Amoxicillin 500mg', 'shape': 'capsule', 'color': 'orange', 'dosage': 'Take 1 capsule every 8 hours'},
            4: {'name': 'Omeprazole 20mg', 'shape': 'capsule', 'color': 'blue', 'dosage': 'Take 1 capsule daily before meals'},
            5: {'name': 'Vitamin D 1000IU', 'shape': 'round', 'color': 'yellow', 'dosage': 'Take 1 tablet daily with breakfast'},
            6: {'name': 'Metformin 500mg', 'shape': 'oval', 'color': 'white', 'dosage': 'Take 1-2 tablets twice daily with meals'},
            7: {'name': 'Lisinopril 5mg', 'shape': 'round', 'color': 'pink', 'dosage': 'Take 1 tablet daily'},
        }
    
    def build_model(self, input_shape=(224, 224, 3), num_classes=8):
        """Build CNN model architecture"""
        model = models.Sequential([
            # Block 1
            layers.Conv2D(32, (3, 3), activation='relu', padding='same', input_shape=input_shape),
            layers.BatchNormalization(),
            layers.Conv2D(32, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Block 2
            layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Block 3
            layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Block 4
            layers.Conv2D(256, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.Conv2D(256, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Flatten and Dense
            layers.Flatten(),
            layers.Dense(512, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.5),
            
            layers.Dense(256, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.5),
            
            # Output
            layers.Dense(num_classes, activation='softmax')
        ])
        
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def create_sample_training_data(self, num_samples=10):
        """Create sample training images for demonstration"""
        os.makedirs('training_data/medication', exist_ok=True)
        
        print("Creating sample medication training data...")
        
        for class_id, med_info in self.medication_classes.items():
            class_dir = f'training_data/medication/class_{class_id}'
            os.makedirs(class_dir, exist_ok=True)
            
            # Create synthetic images
            for i in range(num_samples):
                img = self._generate_synthetic_pill(med_info, (224, 224))
                cv2.imwrite(f'{class_dir}/sample_{i}.jpg', img)
        
        print(f"✓ Created sample training data for {len(self.medication_classes)} medication classes")
    
    def _generate_synthetic_pill(self, med_info, size):
        """Generate synthetic pill image"""
        img = np.ones((size[0], size[1], 3), dtype=np.uint8) * 240
        
        # Define colors
        color_map = {
            'white': (255, 255, 255),
            'orange': (0, 165, 255),
            'blue': (255, 0, 0),
            'pink': (200, 100, 200),
            'yellow': (0, 255, 255),
        }
        
        color = color_map.get(med_info['color'], (255, 255, 255))
        
        # Draw pill shape
        center_x, center_y = size[0] // 2, size[1] // 2
        
        if med_info['shape'] == 'round':
            cv2.circle(img, (center_y, center_x), 60, color, -1)
            cv2.circle(img, (center_y, center_x), 60, (100, 100, 100), 2)
        elif med_info['shape'] == 'capsule':
            cv2.ellipse(img, (center_y, center_x), (50, 80), 0, 0, 360, color, -1)
            cv2.ellipse(img, (center_y, center_x), (50, 80), 0, 0, 360, (100, 100, 100), 2)
        else:  # rectangular/hexagonal
            pts = np.array([[center_y-60, center_x-40], [center_y+60, center_x-40],
                           [center_y+60, center_x+40], [center_y-60, center_x+40]], np.int32)
            cv2.polylines(img, [pts], True, (100, 100, 100), 2)
            cv2.fillPoly(img, [pts], color)
        
        return img
    
    def train(self, epochs=20, batch_size=32):
        """Train the model"""
        print("=" * 70)
        print("MEDICATION MODEL TRAINING")
        print("=" * 70)
        
        # Create sample data
        self.create_sample_training_data(num_samples=15)
        
        # Build model
        self.model = self.build_model(num_classes=len(self.medication_classes))
        print(f"✓ Model built with {len(self.medication_classes)} medication classes")
        
        # Load and preprocess data
        X_train, y_train = self._load_training_data('training_data/medication')
        
        if X_train is None or len(X_train) == 0:
            print("✗ No training data found")
            return
        
        # Split data
        X_train, X_val, y_train, y_val = train_test_split(
            X_train, y_train, test_size=0.2, random_state=42
        )
        
        # Data augmentation
        train_datagen = ImageDataGenerator(
            rotation_range=20,
            width_shift_range=0.2,
            height_shift_range=0.2,
            horizontal_flip=True,
            zoom_range=0.2,
            brightness_range=[0.8, 1.2],
            fill_mode='nearest'
        )
        
        # Train model
        print(f"Training on {len(X_train)} samples...")
        history = self.model.fit(
            train_datagen.flow(X_train, y_train, batch_size=batch_size),
            epochs=epochs,
            validation_data=(X_val, y_val),
            verbose=1
        )
        
        # Save model
        os.makedirs('models', exist_ok=True)
        self.model.save(self.model_path)
        print(f"✓ Model saved to {self.model_path}")
        
        # Save classes
        with open(self.classes_path, 'w') as f:
            json.dump(self.medication_classes, f, indent=2)
        print(f"✓ Classes saved to {self.classes_path}")
        
        return history
    
    def _load_training_data(self, data_dir, img_size=(224, 224)):
        """Load training data from directory"""
        X, y = [], []
        
        if not os.path.exists(data_dir):
            print(f"✗ Training data directory not found: {data_dir}")
            return None, None
        
        for class_dir in sorted(os.listdir(data_dir)):
            class_path = os.path.join(data_dir, class_dir)
            if not os.path.isdir(class_path):
                continue
            
            # Extract class ID
            try:
                class_id = int(class_dir.split('_')[1])
            except:
                continue
            
            # Load images
            for img_file in os.listdir(class_path):
                img_path = os.path.join(class_path, img_file)
                try:
                    img = cv2.imread(img_path)
                    if img is None:
                        continue
                    
                    img = cv2.resize(img, img_size)
                    img = img / 255.0  # Normalize
                    
                    X.append(img)
                    y.append(class_id)
                except Exception as e:
                    print(f"Error loading {img_path}: {e}")
        
        if not X:
            return None, None
        
        X = np.array(X, dtype=np.float32)
        y = keras.utils.to_categorical(y, num_classes=len(self.medication_classes))
        
        print(f"✓ Loaded {len(X)} medication images")
        return X, y


class CurrencyModelTrainer:
    """Train CNN model for currency recognition"""
    
    def __init__(self):
        self.model_path = 'models/currency_model.h5'
        self.classes_path = 'models/currency_classes.json'
        self.model = None
        
        # Define currency classes (Indian Rupees)
        self.currency_classes = {
            0: {'denomination': 50, 'color': 'purple', 'symbol': '₹50'},
            1: {'denomination': 100, 'color': 'light_green', 'symbol': '₹100'},
            2: {'denomination': 200, 'color': 'yellow', 'symbol': '₹200'},
            3: {'denomination': 500, 'color': 'green', 'symbol': '₹500'},
            4: {'denomination': 2000, 'color': 'red', 'symbol': '₹2000'},
        }
    
    def build_model(self, input_shape=(224, 224, 3), num_classes=5):
        """Build CNN model for currency"""
        model = models.Sequential([
            # Block 1
            layers.Conv2D(32, (3, 3), activation='relu', padding='same', input_shape=input_shape),
            layers.BatchNormalization(),
            layers.Conv2D(32, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Block 2
            layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Block 3
            layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
            layers.BatchNormalization(),
            layers.MaxPooling2D((2, 2)),
            layers.Dropout(0.25),
            
            # Flatten and Dense
            layers.Flatten(),
            layers.Dense(256, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.5),
            
            # Output
            layers.Dense(num_classes, activation='softmax')
        ])
        
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def create_sample_training_data(self, num_samples=10):
        """Create sample currency training images"""
        os.makedirs('training_data/currency', exist_ok=True)
        
        print("Creating sample currency training data...")
        
        for class_id, currency_info in self.currency_classes.items():
            class_dir = f'training_data/currency/class_{class_id}'
            os.makedirs(class_dir, exist_ok=True)
            
            # Create synthetic images
            for i in range(num_samples):
                img = self._generate_synthetic_note(currency_info, (224, 224))
                cv2.imwrite(f'{class_dir}/sample_{i}.jpg', img)
        
        print(f"✓ Created sample training data for {len(self.currency_classes)} denominations")
    
    def _generate_synthetic_note(self, currency_info, size):
        """Generate synthetic currency note image"""
        # Color map for notes
        color_map = {
            'purple': (128, 0, 128),
            'light_green': (144, 238, 144),
            'yellow': (0, 255, 255),
            'green': (0, 128, 0),
            'red': (0, 0, 255),
        }
        
        color = color_map.get(currency_info['color'], (200, 200, 200))
        
        # Create base image
        img = np.ones((size[0], size[1], 3), dtype=np.uint8)
        img[:] = color
        
        # Add some texture/pattern
        noise = np.random.randint(0, 30, img.shape, dtype=np.uint8)
        img = cv2.addWeighted(img, 0.8, noise, 0.2, 0)
        
        # Add denomination text
        font = cv2.FONT_HERSHEY_SIMPLEX
        text = f"₹ {currency_info['denomination']}"
        font_scale = 2
        thickness = 3
        text_size = cv2.getTextSize(text, font, font_scale, thickness)[0]
        
        text_x = (size[1] - text_size[0]) // 2
        text_y = (size[0] + text_size[1]) // 2
        
        cv2.putText(img, text, (text_x, text_y), font, font_scale, (255, 255, 255), thickness)
        
        return img
    
    def train(self, epochs=20, batch_size=32):
        """Train the model"""
        print("=" * 70)
        print("CURRENCY MODEL TRAINING")
        print("=" * 70)
        
        # Create sample data
        self.create_sample_training_data(num_samples=15)
        
        # Build model
        self.model = self.build_model(num_classes=len(self.currency_classes))
        print(f"✓ Model built with {len(self.currency_classes)} denomination classes")
        
        # Load and preprocess data
        X_train, y_train = self._load_training_data('training_data/currency')
        
        if X_train is None or len(X_train) == 0:
            print("✗ No training data found")
            return
        
        # Split data
        X_train, X_val, y_train, y_val = train_test_split(
            X_train, y_train, test_size=0.2, random_state=42
        )
        
        # Data augmentation
        train_datagen = ImageDataGenerator(
            rotation_range=15,
            width_shift_range=0.1,
            height_shift_range=0.1,
            horizontal_flip=False,
            zoom_range=0.1,
            brightness_range=[0.9, 1.1],
            fill_mode='nearest'
        )
        
        # Train model
        print(f"Training on {len(X_train)} samples...")
        history = self.model.fit(
            train_datagen.flow(X_train, y_train, batch_size=batch_size),
            epochs=epochs,
            validation_data=(X_val, y_val),
            verbose=1
        )
        
        # Save model
        os.makedirs('models', exist_ok=True)
        self.model.save(self.model_path)
        print(f"✓ Model saved to {self.model_path}")
        
        # Save classes
        with open(self.classes_path, 'w') as f:
            json.dump(self.currency_classes, f, indent=2)
        print(f"✓ Classes saved to {self.classes_path}")
        
        return history
    
    def _load_training_data(self, data_dir, img_size=(224, 224)):
        """Load training data from directory"""
        X, y = [], []
        
        if not os.path.exists(data_dir):
            print(f"✗ Training data directory not found: {data_dir}")
            return None, None
        
        for class_dir in sorted(os.listdir(data_dir)):
            class_path = os.path.join(data_dir, class_dir)
            if not os.path.isdir(class_path):
                continue
            
            # Extract class ID
            try:
                class_id = int(class_dir.split('_')[1])
            except:
                continue
            
            # Load images
            for img_file in os.listdir(class_path):
                img_path = os.path.join(class_path, img_file)
                try:
                    img = cv2.imread(img_path)
                    if img is None:
                        continue
                    
                    img = cv2.resize(img, img_size)
                    img = img / 255.0  # Normalize
                    
                    X.append(img)
                    y.append(class_id)
                except Exception as e:
                    print(f"Error loading {img_path}: {e}")
        
        if not X:
            return None, None
        
        X = np.array(X, dtype=np.float32)
        y = keras.utils.to_categorical(y, num_classes=len(self.currency_classes))
        
        print(f"✓ Loaded {len(X)} currency images")
        return X, y


def main():
    """Train both models"""
    print("\n" + "=" * 70)
    print("DETECTIFY - CUSTOM ML MODEL TRAINING")
    print("=" * 70 + "\n")
    
    # Train medication model
    print("\n[1/2] Training Medication Recognition Model...")
    med_trainer = MedicationModelTrainer()
    med_trainer.train(epochs=15, batch_size=8)
    
    # Train currency model
    print("\n[2/2] Training Currency Recognition Model...")
    curr_trainer = CurrencyModelTrainer()
    curr_trainer.train(epochs=15, batch_size=8)
    
    print("\n" + "=" * 70)
    print("✅ TRAINING COMPLETE!")
    print("=" * 70)
    print("\nModels trained and saved:")
    print("  • models/medication_model.h5")
    print("  • models/currency_model.h5")
    print("\nNext steps:")
    print("  1. Integrate models into app_auth.py")
    print("  2. Replace current detection methods")
    print("  3. Test with real images")
    print("=" * 70 + "\n")


if __name__ == '__main__':
    main()
