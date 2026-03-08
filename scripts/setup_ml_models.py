#!/usr/bin/env python3
"""
DETECTIFY - Integration Helper
Quick commands to set up and integrate ML models
"""

import os
import sys
import subprocess

def install_requirements():
    """Install TensorFlow and dependencies"""
    print("Installing TensorFlow and required packages...")
    packages = [
        'tensorflow',
        'keras',
        'opencv-python',
        'numpy',
        'scikit-learn'
    ]
    
    for package in packages:
        print(f"Installing {package}...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', package, '-q'])
    
    print("✅ All packages installed successfully!")

def train_models():
    """Train ML models"""
    print("\nTraining custom ML models...")
    print("=" * 70)
    
    try:
        from train_ml_models import MedicationModelTrainer, CurrencyModelTrainer
        
        # Train medication model
        print("\n[1/2] Training Medication Model...")
        med_trainer = MedicationModelTrainer()
        med_trainer.train(epochs=15, batch_size=8)
        
        # Train currency model
        print("\n[2/2] Training Currency Model...")
        curr_trainer = CurrencyModelTrainer()
        curr_trainer.train(epochs=15, batch_size=8)
        
        print("\n" + "=" * 70)
        print("✅ Models trained and saved successfully!")
        print("=" * 70)
        
        return True
    except Exception as e:
        print(f"❌ Error during training: {e}")
        return False

def test_predictions():
    """Test trained models"""
    print("\nTesting trained models...")
    
    try:
        from ml_predictor import get_medication_predictor, get_currency_predictor
        import cv2
        import numpy as np
        
        print("✓ Loading predictors...")
        med_predictor = get_medication_predictor()
        curr_predictor = get_currency_predictor()
        
        if not med_predictor.ready:
            print("❌ Medication model not ready. Train first!")
            return False
        
        if not curr_predictor.ready:
            print("❌ Currency model not ready. Train first!")
            return False
        
        print("✅ Both models loaded successfully!")
        print("\nNext steps:")
        print("1. Integrate models into app_auth.py")
        print("2. Collect real training images")
        print("3. Retrain models with your data")
        print("4. Deploy to production")
        
        return True
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        return False

def show_integration_example():
    """Show code example for integration"""
    example = """
// ============================================
// INTEGRATION EXAMPLE FOR app_auth.py
// ============================================

# Add this to your app_auth.py:

from ml_predictor import get_medication_predictor, get_currency_predictor

@app.route('/api/detect/medicine', methods=['POST'])
def detect_medicine():
    '''Detect medication using ML model'''
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400
    
    try:
        file = request.files['image']
        image_data = file.read()
        
        # Use ML model for prediction
        predictor = get_medication_predictor()
        result = predictor.predict(image_data)
        
        if not result:
            return jsonify({'error': 'Failed to predict'}), 500
        
        if not result['success']:
            return jsonify({
                'success': False,
                'error': result['result'],
                'confidence': result['confidence']
            }), 400
        
        # Save to database
        confidence = result['confidence']
        result_text = result['result']
        
        success, img_encoded = cv2.imencode('.jpg', 
            cv2.imdecode(np.frombuffer(image_data, np.uint8), cv2.IMREAD_COLOR))
        img_data = img_encoded.tobytes()
        
        if not save_scan_to_history('medicine', result_text, img_data, confidence):
            return jsonify({'error': 'Failed to save scan history'}), 500
        
        try:
            speak(result_text)
        except:
            pass
        
        return jsonify({
            'success': True,
            'result': result_text,
            'confidence': round(confidence, 2),
            'timestamp': datetime.now().isoformat()
        }), 200
    
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({'error': f'Detection failed: {str(e)}'}), 500

@app.route('/api/detect/currency', methods=['POST'])
def detect_currency():
    '''Detect currency using ML model'''
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400
    
    try:
        file = request.files['image']
        image_data = file.read()
        
        # Use ML model for prediction
        predictor = get_currency_predictor()
        result = predictor.predict(image_data)
        
        if not result:
            return jsonify({'error': 'Failed to predict'}), 500
        
        if not result['success']:
            return jsonify({
                'success': False,
                'error': result['result'],
                'confidence': result['confidence']
            }), 400
        
        # Save to database
        confidence = result['confidence']
        result_text = f"Detected: {result['symbol']} - Total: ₹{result['denomination']}"
        
        success, img_encoded = cv2.imencode('.jpg',
            cv2.imdecode(np.frombuffer(image_data, np.uint8), cv2.IMREAD_COLOR))
        img_data = img_encoded.tobytes()
        
        if not save_scan_to_history('currency', result_text, img_data, confidence):
            return jsonify({'error': 'Failed to save scan history'}), 500
        
        try:
            speak(result_text)
        except:
            pass
        
        return jsonify({
            'success': True,
            'result': result_text,
            'confidence': round(confidence, 2),
            'timestamp': datetime.now().isoformat()
        }), 200
    
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({'error': f'Detection failed: {str(e)}'}), 500
"""
    
    print(example)
    
    # Save example to file
    with open('INTEGRATION_EXAMPLE.py', 'w') as f:
        f.write(example)
    
    print("\n✅ Integration example saved to INTEGRATION_EXAMPLE.py")

def main():
    """Main menu"""
    print("\n" + "=" * 70)
    print("DETECTIFY - ML Models Integration Helper")
    print("=" * 70)
    
    print("\nOptions:")
    print("1. Install TensorFlow and dependencies")
    print("2. Train ML models")
    print("3. Test trained models")
    print("4. Show integration example")
    print("5. Full setup (1 + 2 + 3 + 4)")
    print("0. Exit")
    
    choice = input("\nSelect option (0-5): ").strip()
    
    if choice == '0':
        print("Exiting...")
        sys.exit(0)
    elif choice == '1':
        install_requirements()
    elif choice == '2':
        train_models()
    elif choice == '3':
        test_predictions()
    elif choice == '4':
        show_integration_example()
    elif choice == '5':
        print("\nStarting full setup...\n")
        if install_requirements():
            print()
            if train_models():
                print()
                if test_predictions():
                    print()
                    show_integration_example()
    else:
        print("❌ Invalid option!")
    
    print("\n" + "=" * 70)
    print("\nFor detailed information, see:")
    print("  • ML_SETUP_COMPLETE.md")
    print("  • ML_MODEL_TRAINING_GUIDE.md")
    print("  • INTEGRATION_EXAMPLE.py")
    print("=" * 70 + "\n")

if __name__ == '__main__':
    main()
