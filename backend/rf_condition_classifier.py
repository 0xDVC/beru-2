import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.experimental import enable_iterative_imputer
from sklearn.impute import IterativeImputer
from sklearn.utils import resample
import joblib

class RFConditionClassifier:
    def __init__(self):
        self.lencoders = {}
        self.scaler = None
        self.mice_imputer = None
        self.model = None
        self.feature_names = [
            'Accelerometer 1 (m/s^2)', 'Microphone (V)',
            'Accelerometer 2 (m/s^2)', 'Accelerometer 3 (m/s^2)',
            'Temperature (Celsius)'
        ]
        self.target_name = 'Condition'

    def oversample_data(self, df):
        """
        Oversample data to balance classes - exactly as done in notebook
        """
        # Separate data by condition
        HM = df[df.Condition == 'HM']
        RF = df[df.Condition == 'RF']
        BF = df[df.Condition == 'BF']
        SF = df[df.Condition == 'SF']
        
        # Oversample HM, BF, SF to match RF count
        HM_oversampled = resample(
            HM, replace=True, n_samples=len(RF), random_state=123
        )
        BF_oversampled = resample(
            BF, replace=True, n_samples=len(RF), random_state=123
        )
        SF_oversampled = resample(
            SF, replace=True, n_samples=len(RF), random_state=123
        )
        
        # Concatenate all oversampled data
        oversampled = pd.concat([RF, HM_oversampled, BF_oversampled, SF_oversampled])
        return oversampled

    def remove_outliers(self, df):
        """
        Remove outliers using IQR method - exactly as done in notebook
        """
        Q1 = df.quantile(0.25)
        Q3 = df.quantile(0.75)
        IQR = Q3 - Q1
        return df[~((df < (Q1 - 1.5 * IQR)) | (df > (Q3 + 1.5 * IQR))).any(axis=1)]

    def fit(self, df):
        """
        Fit the model following the exact pipeline from the notebook:
        1. Oversample data to balance classes
        2. Label encode the target
        3. Impute missing values
        4. Remove outliers
        5. Downsample to 50,000 rows
        6. Split and scale features
        7. Train Random Forest
        """
        print("Starting data preprocessing pipeline...")
        
        # Step 1: Oversample data to balance classes
        print("Step 1: Oversampling data to balance classes...")
        oversampled = self.oversample_data(df)
        print(f"Oversampled data shape: {oversampled.shape}")
        
        # Step 2: Label encode the target
        print("Step 2: Label encoding target...")
        self.lencoders[self.target_name] = LabelEncoder()
        oversampled[self.target_name] = self.lencoders[self.target_name].fit_transform(oversampled[self.target_name])
        
        # Step 3: Impute missing values
        print("Step 3: Imputing missing values...")
        self.mice_imputer = IterativeImputer()
        oversampled[self.feature_names] = self.mice_imputer.fit_transform(oversampled[self.feature_names])
        
        # Step 4: Remove outliers
        print("Step 4: Removing outliers...")
        cleaned_data = self.remove_outliers(oversampled)
        print(f"Data shape after outlier removal: {cleaned_data.shape}")
        
        # Step 5: Downsample to 50,000 rows (as done in notebook)
        print("Step 5: Downsampling to 50,000 rows...")
        if len(cleaned_data) > 50000:
            cleaned_data = cleaned_data.sample(n=50000, random_state=42).reset_index(drop=True)
        print(f"Final data shape: {cleaned_data.shape}")
        
        # Step 6: Prepare features and target
        features = cleaned_data[self.feature_names]
        target = cleaned_data[self.target_name]
        
        # Step 7: Split data (75% train, 25% test)
        from sklearn.model_selection import train_test_split
        X_train, X_test, y_train, y_test = train_test_split(
            features, target, test_size=0.25, random_state=12345, stratify=target
        )
        
        # Step 8: Scale features
        print("Step 8: Scaling features...")
        self.scaler = StandardScaler()
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Step 9: Train Random Forest
        print("Step 9: Training Random Forest model...")
        params_rf = {
            'max_depth': 16,
            'min_samples_leaf': 1,
            'min_samples_split': 2,
            'n_estimators': 100,
            'random_state': 12345
        }
        self.model = RandomForestClassifier(**params_rf)
        self.model.fit(X_train_scaled, y_train)
        
        # Step 10: Evaluate model
        print("Step 10: Evaluating model...")
        y_pred = self.model.predict(X_test_scaled)
        from sklearn.metrics import accuracy_score, classification_report
        accuracy = accuracy_score(y_test, y_pred)
        print(f"Model accuracy: {accuracy:.4f}")
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred))
        
        print("Model training completed successfully!")

    def predict(self, X):
        """
        Predict using the trained model
        """
        X_proc = X.copy()
        if 'Condition' in X_proc.columns:
            X_proc = X_proc.drop(columns=['Condition'])
        
        # Ensure we have all required features
        missing_features = set(self.feature_names) - set(X_proc.columns)
        if missing_features:
            raise ValueError(f"Missing required features: {missing_features}")
        
        # Apply imputation and scaling
        X_imputed = self.mice_imputer.transform(X_proc[self.feature_names])
        X_scaled = self.scaler.transform(X_imputed)
        
        return self.model.predict(X_scaled)

    def predict_proba(self, X):
        """
        Predict probabilities using the trained model
        """
        X_proc = X.copy()
        if 'Condition' in X_proc.columns:
            X_proc = X_proc.drop(columns=['Condition'])
        
        # Ensure we have all required features
        missing_features = set(self.feature_names) - set(X_proc.columns)
        if missing_features:
            raise ValueError(f"Missing required features: {missing_features}")
        
        # Apply imputation and scaling
        X_imputed = self.mice_imputer.transform(X_proc[self.feature_names])
        X_scaled = self.scaler.transform(X_imputed)
        
        return self.model.predict_proba(X_scaled)

    def get_class_labels(self):
        """
        Get the class labels (decoded from numeric to string)
        """
        if self.model is not None and self.target_name in self.lencoders:
            # Return the original string labels
            return self.lencoders[self.target_name].classes_
        return None

    def save(self, path_prefix):
        """
        Save the trained model and preprocessors
        """
        joblib.dump(self.model, f'{path_prefix}_model.joblib')
        joblib.dump(self.scaler, f'{path_prefix}_scaler.joblib')
        joblib.dump(self.mice_imputer, f'{path_prefix}_imputer.joblib')
        joblib.dump(self.lencoders, f'{path_prefix}_lencoders.joblib')
        print(f"Model saved to {path_prefix}_*.joblib files")

    def load(self, path_prefix):
        """
        Load the trained model and preprocessors
        """
        self.model = joblib.load(f'{path_prefix}_model.joblib')
        self.scaler = joblib.load(f'{path_prefix}_scaler.joblib')
        self.mice_imputer = joblib.load(f'{path_prefix}_imputer.joblib')
        self.lencoders = joblib.load(f'{path_prefix}_lencoders.joblib')
        print(f"Model loaded from {path_prefix}_*.joblib files")