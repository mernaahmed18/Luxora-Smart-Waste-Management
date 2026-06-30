import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
import joblib
import os
import datetime

MODEL_PATH = "fill_model.joblib"
ENCODER_PATH = "bin_encoder.joblib"

class MLPredictor:
    def __init__(self):
        self.model = None
        self.encoder = None

    def _prepare_training_data(self, df):
        # We need to extract filling cycles
        # Target: Given Bin_ID, Current_Fill_Level, and Hour_of_Day, predict Hours_to_80
        
        training_records = []
        df['Timestamp'] = pd.to_datetime(df['Timestamp'], format='mixed', errors='coerce')
        df = df.dropna(subset=['Timestamp', 'Fill_Level']).sort_values('Timestamp')
        
        for bin_id, group in df.groupby('Bin_ID'):
            group = group.reset_index(drop=True)
            
            # Find collection points (drop > 30%)
            diffs = group['Fill_Level'].diff()
            collection_indices = group.index[diffs < -30].tolist()
            
            # Create cycles
            cycle_starts = [0] + collection_indices
            cycle_ends = collection_indices + [len(group)]
            
            for start, end in zip(cycle_starts, cycle_ends):
                cycle = group.iloc[start:end]
                
                # We only care about predicting time to 80%
                # So we find the first time it hits >= 80 in this cycle
                hits_80 = cycle[cycle['Fill_Level'] >= 80]
                if len(hits_80) > 0:
                    target_time = hits_80.iloc[0]['Timestamp']
                    
                    # For every point in the cycle BEFORE hitting 80%, calculate hours to target
                    pre_80 = cycle[cycle['Timestamp'] < target_time]
                    for _, row in pre_80.iterrows():
                        hours_to_80 = (target_time - row['Timestamp']).total_seconds() / 3600.0
                        if hours_to_80 > 0:
                            training_records.append({
                                'Bin_ID': bin_id,
                                'Current_Fill': row['Fill_Level'],
                                'Hour': row['Timestamp'].hour,
                                'Hours_to_80': hours_to_80
                            })
                            
        return pd.DataFrame(training_records)

    def train_and_save(self, df):
        print("Preparing training data from historical records...")
        train_df = self._prepare_training_data(df)
        
        if len(train_df) < 10:
            print("Not enough historical cycles to train a reliable ML model.")
            return False
            
        print(f"Training on {len(train_df)} historical snapshots...")
        
        self.encoder = LabelEncoder()
        train_df['Bin_Encoded'] = self.encoder.fit_transform(train_df['Bin_ID'])
        
        X = train_df[['Bin_Encoded', 'Current_Fill', 'Hour']]
        y = train_df['Hours_to_80']
        
        self.model = RandomForestRegressor(n_estimators=50, max_depth=10, random_state=42)
        self.model.fit(X, y)
        
        joblib.dump(self.model, MODEL_PATH)
        joblib.dump(self.encoder, ENCODER_PATH)
        print("Model trained and saved successfully.")
        return True

    def load_model(self):
        if os.path.exists(MODEL_PATH) and os.path.exists(ENCODER_PATH):
            self.model = joblib.load(MODEL_PATH)
            self.encoder = joblib.load(ENCODER_PATH)
            return True
        return False

    def predict(self, bin_id, current_fill, current_hour):
        if not self.model or not self.encoder:
            if not self.load_model():
                return None # Model not trained
                
        if current_fill >= 80:
            return 0.0
            
        try:
            # Handle unknown bins gracefully
            if bin_id in self.encoder.classes_:
                bin_encoded = self.encoder.transform([bin_id])[0]
            else:
                bin_encoded = 0 # default
                
            X_pred = pd.DataFrame({
                'Bin_Encoded': [bin_encoded],
                'Current_Fill': [current_fill],
                'Hour': [current_hour]
            })
            
            pred = self.model.predict(X_pred)[0]
            return max(pred, 0.01) # Minimum 0.01 hours (~36 seconds)
            
        except Exception as e:
            print(f"Prediction error: {e}")
            return None

# Singleton instance
_predictor = MLPredictor()

def train_model_if_needed():
    if not os.path.exists(MODEL_PATH):
        try:
            df = pd.read_csv('data.csv', encoding='utf-8-sig')
            _predictor.train_and_save(df)
        except Exception as e:
            print(f"Error training model: {e}")

def get_ml_prediction(bin_id, current_fill):
    now = datetime.datetime.now().hour
    return _predictor.predict(bin_id, current_fill, now)

if __name__ == "__main__":
    train_model_if_needed()
    print("Test Prediction for BIN-01 at 50%:", get_ml_prediction("BIN-01", 50))
