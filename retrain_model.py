#!/usr/bin/env python3
"""
Script to retrain the Random Forest model with the exact preprocessing pipeline from the notebook.
This ensures our system matches the original training process exactly.
"""

import pandas as pd
import numpy as np
import sys
import os

# Add the backend directory to the path
sys.path.append('backend')

from rf_condition_classifier import RFConditionClassifier

def main():
    print("🚀 Starting model retraining with exact notebook preprocessing pipeline...")
    
    # Step 1: Load all datasets
    print("\n📊 Step 1: Loading datasets...")
    try:
        data1 = pd.read_csv('Data1.csv')
        data2 = pd.read_csv('Data2.csv')
        data3 = pd.read_csv('Data3.csv')
        data4 = pd.read_csv('Data4.csv')
        data5 = pd.read_csv('Data5.csv')
        print(f"✅ Loaded datasets: {len(data1)}, {len(data2)}, {len(data3)}, {len(data4)}, {len(data5)} rows each")
    except FileNotFoundError as e:
        print(f"❌ Error loading datasets: {e}")
        print("Make sure all Data1.csv through Data5.csv files are in the current directory.")
        return
    
    # Step 2: Concatenate all data
    print("\n🔗 Step 2: Concatenating datasets...")
    full_data = pd.concat([data1, data2, data3, data4, data5], ignore_index=True)
    print(f"✅ Combined dataset shape: {full_data.shape}")
    
    # Step 3: Check data distribution
    print("\n📈 Step 3: Checking data distribution...")
    condition_counts = full_data['Condition'].value_counts()
    print("Original data distribution:")
    for condition, count in condition_counts.items():
        print(f"  {condition}: {count:,} samples")
    
    # Step 4: Initialize and train the model
    print("\n🤖 Step 4: Training Random Forest model...")
    clf = RFConditionClassifier()
    
    try:
        clf.fit(full_data)
        print("✅ Model training completed successfully!")
    except Exception as e:
        print(f"❌ Error during training: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Step 5: Save the model
    print("\n💾 Step 5: Saving model...")
    try:
        # Create directory if it doesn't exist
        os.makedirs('backend/rf_model', exist_ok=True)
        clf.save('backend/rf_model/rf_condition')
        print("✅ Model saved successfully!")
    except Exception as e:
        print(f"❌ Error saving model: {e}")
        return
    
    # Step 6: Test the model
    print("\n🧪 Step 6: Testing model with sample data...")
    try:
        # Test with the same sample data from the notebook
        test_data = pd.DataFrame({
            'Accelerometer 1 (m/s^2)': [7.5],
            'Microphone (V)': [-0.01],
            'Accelerometer 2 (m/s^2)': [13],
            'Accelerometer 3 (m/s^2)': [-8],
            'Temperature (Celsius)': [27]
        })
        
        proba = clf.predict_proba(test_data)[0]
        class_labels = clf.get_class_labels()
        
        print("Test prediction results:")
        for label, prob in zip(class_labels, proba):
            print(f"  {label}: {prob*100:.2f}%")
        
        print("✅ Model test completed successfully!")
        
    except Exception as e:
        print(f"❌ Error testing model: {e}")
        import traceback
        traceback.print_exc()
        return
    
    print("\n🎉 Model retraining completed successfully!")
    print("\n📋 Summary:")
    print(f"  - Original data: {len(full_data):,} samples")
    print(f"  - Model saved to: backend/rf_model/rf_condition_*.joblib")
    print(f"  - Class labels: {list(clf.get_class_labels())}")
    print("\n🚀 Your Digital Twin system is now ready with the exact preprocessing pipeline!")

if __name__ == "__main__":
    main() 