import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
from sklearn.impute import SimpleImputer
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

class AstronautHealthRealDataML:
    def __init__(self):
        self.vitals_df = None
        self.symptoms_df = None
        self.medications_df = None
        self.merged_df = None
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.treatment_label_encoder = LabelEncoder()
        self.thresholds = {}
        
    def load_all_data(self):
        print("=" * 80)
        print("LOADING ALL REAL ASTRONAUT DATA")
        print("=" * 80)
        
        vitals_list = []
        symptoms_list = []
        meds_list = []
        
        vitals_path = Path('CRF_Campaign_3_Daily_Vitals')
        symptoms_path = Path('CRF_Campaign_3_Symptom_Complaint')
        meds_path = Path('CRF_Campaign_3_Medication_Log')
        
        for csv_file in vitals_path.glob('*.csv'):
            try:
                df = pd.read_csv(csv_file)
                vitals_list.append(df)
            except:
                pass
        
        for csv_file in symptoms_path.glob('*.csv'):
            try:
                df = pd.read_csv(csv_file)
                symptoms_list.append(df)
            except:
                pass
                
        for csv_file in meds_path.glob('*.csv'):
            try:
                df = pd.read_csv(csv_file)
                meds_list.append(df)
            except:
                pass
        
        self.vitals_df = pd.concat(vitals_list, ignore_index=True) if vitals_list else None
        self.symptoms_df = pd.concat(symptoms_list, ignore_index=True) if symptoms_list else None
        self.medications_df = pd.concat(meds_list, ignore_index=True) if meds_list else None
        
        print(f"✓ Vitals: {len(self.vitals_df)} records from {len(vitals_list)} files")
        print(f"✓ Symptoms: {len(self.symptoms_df)} records from {len(symptoms_list)} files")
        print(f"✓ Medications: {len(self.medications_df)} records from {len(meds_list)} files")
        
    def explore_data_structure(self):
        print("\n" + "=" * 80)
        print("DATA STRUCTURE ANALYSIS")
        print("=" * 80)
        
        print("\n--- VITALS COLUMNS ---")
        print(self.vitals_df.columns.tolist())
        
        print("\n--- SYMPTOMS COLUMNS ---")
        print(self.symptoms_df.columns.tolist())
        
        print("\n--- MEDICATIONS COLUMNS ---")
        print(self.medications_df.columns.tolist())
        
        print("\n--- SYMPTOM TYPES (DISEASES) ---")
        if 'Symptom/Complaint' in self.symptoms_df.columns:
            symptom_col = 'Symptom/Complaint'
        elif 'Symptom' in self.symptoms_df.columns:
            symptom_col = 'Symptom'
        else:
            symptom_col = None
            
        if symptom_col:
            print(self.symptoms_df[symptom_col].value_counts().head(20))
        
        print("\n--- INTERVENTIONS (TREATMENTS) ---")
        if 'Intervention' in self.symptoms_df.columns:
            print(self.symptoms_df['Intervention'].value_counts().head(20))
        if 'Action_Taken' in self.symptoms_df.columns:
            print(self.symptoms_df['Action_Taken'].value_counts().head(10))
    
    def prepare_training_data(self):
        print("\n" + "=" * 80)
        print("PREPARING TRAINING DATASET FROM REAL DATA")
        print("=" * 80)
        
        vitals = self.vitals_df.copy()
        symptoms = self.symptoms_df.copy()
        
        vitals['Date'] = pd.to_datetime(vitals['Date'], errors='coerce')
        symptoms['Date'] = pd.to_datetime(symptoms['Date'], errors='coerce')
        
        vitals = vitals.rename(columns={'Subject': 'SubjectID'})
        symptoms = symptoms.rename(columns={'Subject': 'SubjectID'})
        
        if 'Symptom/Complaint' in symptoms.columns:
            symptom_col = 'Symptom/Complaint'
        elif 'Symptom' in symptoms.columns:
            symptom_col = 'Symptom'
        else:
            symptom_col = None
        
        if symptom_col:
            symptoms['Disease'] = symptoms[symptom_col].apply(self._categorize_symptom)
            symptoms['Treatment'] = symptoms.apply(self._extract_treatment, axis=1)
            
            if 'Pain_Score' in symptoms.columns:
                symptoms['Pain_Score'] = pd.to_numeric(symptoms['Pain_Score'], errors='coerce')
        
        vital_features = ['Pulse', 'Blood Pressure, systolic', 'Blood Pressure, diastolic',
                         'Respiration rate', 'Weight', 'Temperature, body (Celsius)']
        
        vitals_clean = vitals[['SubjectID', 'Date', 'BR_Day'] + vital_features].copy()
        
        symptom_cols = ['SubjectID', 'Date', 'BR_Day', 'Disease', 'Treatment']
        if 'Pain_Score' in symptoms.columns:
            symptom_cols.append('Pain_Score')
        symptoms_clean = symptoms[symptom_cols].copy()
        
        merged = pd.merge(vitals_clean, symptoms_clean, 
                         on=['SubjectID', 'Date', 'BR_Day'], 
                         how='inner')
        
        print(f"✓ Merged {len(merged)} records with vitals + symptoms")
        
        for col in vital_features:
            merged[col] = pd.to_numeric(merged[col], errors='coerce')
        
        if 'Pain_Score' in merged.columns:
            merged['Pain_Score'] = merged['Pain_Score'].fillna(0)
        
        agg_dict = {}
        for col in vital_features:
            agg_dict[col] = 'mean'
        agg_dict['Disease'] = 'first'
        agg_dict['Treatment'] = 'first'
        if 'Pain_Score' in merged.columns:
            agg_dict['Pain_Score'] = 'max'
        
        merged_grouped = merged.groupby(['SubjectID', 'BR_Day']).agg(agg_dict).reset_index()
        
        print(f"✓ Grouped by Subject+Day: {len(merged_grouped)} samples")
        
        merged_grouped = merged_grouped.dropna(subset=['Disease'])
        merged_grouped = merged_grouped[merged_grouped['Disease'] != 'Unknown']
        
        disease_counts = merged_grouped['Disease'].value_counts()
        valid_diseases = disease_counts[disease_counts >= 10].index
        merged_grouped = merged_grouped[merged_grouped['Disease'].isin(valid_diseases)]
        
        print(f"✓ Final dataset (diseases with ≥10 samples): {len(merged_grouped)} samples")
        print(f"\n--- DISEASE DISTRIBUTION ---")
        print(merged_grouped['Disease'].value_counts())
        
        print(f"\n--- TREATMENT DISTRIBUTION ---")
        print(merged_grouped['Treatment'].value_counts().head(15))
        
        self.merged_df = merged_grouped
        return merged_grouped
    
    def _categorize_symptom(self, symptom):
        if pd.isna(symptom):
            return 'Unknown'
        symptom = str(symptom).lower()
        
        if 'headache' in symptom or 'ha ' in symptom or ' ha' in symptom:
            return 'Headache'
        elif 'back' in symptom and 'pain' in symptom:
            return 'Back_Pain'
        elif 'pain' in symptom or 'ache' in symptom:
            return 'Pain'
        elif 'nausea' in symptom or 'vomit' in symptom or 'emesis' in symptom:
            return 'Gastrointestinal'
        elif 'sleep' in symptom or 'insomnia' in symptom:
            return 'Sleep_Disorder'
        elif 'dizz' in symptom or 'vertigo' in symptom:
            return 'Dizziness'
        elif 'congest' in symptom or 'nasal' in symptom or 'sinus' in symptom:
            return 'Respiratory'
        elif 'stiff' in symptom or 'sore' in symptom or 'muscle' in symptom:
            return 'Musculoskeletal'
        elif 'tooth' in symptom or 'dental' in symptom:
            return 'Dental'
        elif 'eye' in symptom or 'vision' in symptom:
            return 'Visual'
        else:
            return 'Other_Symptom'
    
    def _extract_treatment(self, row):
        intervention = str(row.get('Intervention', ''))
        action = str(row.get('Action_Taken', ''))
        
        treatment = intervention if intervention != 'nan' else action
        treatment = str(treatment).lower()
        
        if 'tylenol' in treatment or 'acetaminophen' in treatment:
            return 'Acetaminophen'
        elif 'motrin' in treatment or 'ibuprofen' in treatment:
            return 'Ibuprofen'
        elif 'ambien' in treatment:
            return 'Ambien'
        elif 'heating pad' in treatment or 'heat' in treatment:
            return 'Heating_Pad'
        elif 'ice' in treatment or 'cool compress' in treatment:
            return 'Ice_Pack'
        elif 'nasal spray' in treatment:
            return 'Nasal_Spray'
        elif 'assess' in treatment and 'medication' not in treatment:
            return 'Assessment_Only'
        elif 'no action' in treatment or 'no meds' in treatment:
            return 'No_Treatment'
        elif 'physician' in treatment or 'doctor' in treatment:
            return 'Medical_Consultation'
        else:
            return 'Other_Treatment'
    
    def calculate_thresholds(self, X, y):
        print("\n" + "=" * 80)
        print("CALCULATING CLINICAL THRESHOLDS")
        print("=" * 80)
        
        feature_names = ['Pulse', 'BP_Systolic', 'BP_Diastolic', 
                        'Respiration', 'Weight', 'Temperature']
        
        headache_mask = (y == 'Headache')
        pain_mask = np.isin(y, ['Headache', 'Back_Pain', 'Pain'])
        healthy_mask = ~pain_mask
        
        for i, feature in enumerate(feature_names):
            if i < X.shape[1]:
                healthy_vals = X[healthy_mask, i]
                pain_vals = X[pain_mask, i]
                
                healthy_vals = healthy_vals[~np.isnan(healthy_vals)]
                pain_vals = pain_vals[~np.isnan(pain_vals)]
                
                if len(healthy_vals) > 0 and len(pain_vals) > 0:
                    threshold = (np.mean(healthy_vals) + np.mean(pain_vals)) / 2
                    self.thresholds[feature] = {
                        'threshold': threshold,
                        'healthy_mean': np.mean(healthy_vals),
                        'healthy_std': np.std(healthy_vals),
                        'pain_mean': np.mean(pain_vals),
                        'pain_std': np.std(pain_vals)
                    }
                    
                    print(f"\n{feature}:")
                    print(f"  Healthy: {np.mean(healthy_vals):.2f} ± {np.std(healthy_vals):.2f}")
                    print(f"  With Pain: {np.mean(pain_vals):.2f} ± {np.std(pain_vals):.2f}")
                    print(f"  Threshold: {threshold:.2f}")
    
    def train_disease_model(self):
        print("\n" + "=" * 80)
        print("TRAINING DISEASE DETECTION MODEL")
        print("=" * 80)
        
        feature_cols = ['Pulse', 'Blood Pressure, systolic', 'Blood Pressure, diastolic',
                       'Respiration rate', 'Weight', 'Temperature, body (Celsius)']
        
        if 'Pain_Score' in self.merged_df.columns:
            feature_cols.append('Pain_Score')
        
        X = self.merged_df[feature_cols].values
        y = self.merged_df['Disease'].values
        
        imputer = SimpleImputer(strategy='mean')
        X = imputer.fit_transform(X)
        
        self.calculate_thresholds(X, y)
        
        y_encoded = self.label_encoder.fit_transform(y)
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y_encoded, test_size=0.25, random_state=42, stratify=y_encoded
        )
        
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        self.model = MLPClassifier(
            hidden_layer_sizes=(64, 32, 16),
            activation='relu',
            solver='adam',
            max_iter=1000,
            random_state=42,
            early_stopping=True,
            validation_fraction=0.15,
            learning_rate_init=0.001
        )
        
        print("Training MLP [64→32→16] architecture...")
        self.model.fit(X_train_scaled, y_train)
        
        y_pred = self.model.predict(X_test_scaled)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"\n✓ Test Accuracy: {accuracy:.4f}")
        print(f"✓ Iterations: {self.model.n_iter_}")
        print(f"✓ Loss: {self.model.loss_:.4f}")
        
        cv_scores = cross_val_score(self.model, X_train_scaled, y_train, cv=5)
        print(f"✓ Cross-validation: {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")
        
        return X_train_scaled, X_test_scaled, y_train, y_test, y_pred
    
    def train_treatment_model(self):
        print("\n" + "=" * 80)
        print("TRAINING TREATMENT RECOMMENDATION MODEL")
        print("=" * 80)
        
        feature_cols = ['Pulse', 'Blood Pressure, systolic', 'Blood Pressure, diastolic',
                       'Respiration rate', 'Weight', 'Temperature, body (Celsius)']
        
        if 'Pain_Score' in self.merged_df.columns:
            feature_cols.append('Pain_Score')
        
        X = self.merged_df[feature_cols].values
        y_treatment = self.merged_df['Treatment'].values
        
        imputer = SimpleImputer(strategy='mean')
        X = imputer.fit_transform(X)
        
        y_treatment_encoded = self.treatment_label_encoder.fit_transform(y_treatment)
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y_treatment_encoded, test_size=0.25, random_state=42
        )
        
        treatment_scaler = StandardScaler()
        X_train_scaled = treatment_scaler.fit_transform(X_train)
        X_test_scaled = treatment_scaler.transform(X_test)
        
        treatment_model = MLPClassifier(
            hidden_layer_sizes=(32, 16),
            activation='relu',
            solver='adam',
            max_iter=500,
            random_state=42
        )
        
        treatment_model.fit(X_train_scaled, y_train)
        y_pred = treatment_model.predict(X_test_scaled)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"✓ Treatment Model Accuracy: {accuracy:.4f}")
        
        return treatment_model
    
    def visualize_results(self, X_train, X_test, y_train, y_test, y_pred):
        print("\n" + "=" * 80)
        print("GENERATING VISUALIZATIONS")
        print("=" * 80)
        
        fig = plt.figure(figsize=(20, 12))
        
        plt.subplot(2, 3, 1)
        plt.plot(self.model.loss_curve_)
        plt.title('Training Loss Curve', fontsize=14, fontweight='bold')
        plt.xlabel('Iterations')
        plt.ylabel('Loss')
        plt.grid(True, alpha=0.3)
        
        plt.subplot(2, 3, 2)
        cm = confusion_matrix(y_test, y_pred)
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                   xticklabels=self.label_encoder.classes_,
                   yticklabels=self.label_encoder.classes_)
        plt.title('Confusion Matrix - Disease Detection', fontsize=14, fontweight='bold')
        plt.ylabel('True Disease')
        plt.xlabel('Predicted Disease')
        plt.xticks(rotation=45, ha='right')
        plt.yticks(rotation=0)
        
        plt.subplot(2, 3, 3)
        report_dict = classification_report(y_test, y_pred,
                                           target_names=self.label_encoder.classes_,
                                           output_dict=True, zero_division=0)
        metrics_df = pd.DataFrame(report_dict).transpose()
        metrics_df = metrics_df.iloc[:-3, :3]
        metrics_df.plot(kind='bar', ax=plt.gca())
        plt.title('Classification Metrics by Disease', fontsize=14, fontweight='bold')
        plt.ylabel('Score')
        plt.xticks(rotation=45, ha='right')
        plt.legend(['Precision', 'Recall', 'F1-Score'])
        plt.grid(True, alpha=0.3, axis='y')
        
        plt.subplot(2, 3, 4)
        feature_names = ['Pulse', 'BP_Sys', 'BP_Dia', 'Resp', 'Weight', 'Temp']
        if 'Pain_Score' in self.merged_df.columns:
            feature_names.append('Pain')
        feature_importance = np.abs(self.model.coefs_[0]).mean(axis=1)
        feature_importance = feature_importance / feature_importance.sum()
        colors = plt.cm.viridis(np.linspace(0, 1, len(feature_importance)))
        plt.barh(feature_names, feature_importance, color=colors)
        plt.title('Feature Importance', fontsize=14, fontweight='bold')
        plt.xlabel('Relative Importance')
        
        plt.subplot(2, 3, 5)
        disease_counts = self.merged_df['Disease'].value_counts()
        plt.bar(range(len(disease_counts)), disease_counts.values, color='steelblue')
        plt.xticks(range(len(disease_counts)), disease_counts.index, rotation=45, ha='right')
        plt.title('Disease Distribution in Dataset', fontsize=14, fontweight='bold')
        plt.ylabel('Count')
        plt.grid(True, alpha=0.3, axis='y')
        
        plt.subplot(2, 3, 6)
        treatment_counts = self.merged_df['Treatment'].value_counts().head(10)
        plt.barh(range(len(treatment_counts)), treatment_counts.values, color='coral')
        plt.yticks(range(len(treatment_counts)), treatment_counts.index)
        plt.title('Top 10 Treatments Used', fontsize=14, fontweight='bold')
        plt.xlabel('Count')
        plt.grid(True, alpha=0.3, axis='x')
        
        plt.tight_layout()
        plt.savefig('astronaut_health_real_data_results.png', dpi=300, bbox_inches='tight')
        print("✓ Saved: astronaut_health_real_data_results.png")
        plt.close()
    
    def generate_report(self, y_test, y_pred):
        print("\n" + "=" * 80)
        print("COMPREHENSIVE REPORT - REAL DATA MODEL")
        print("=" * 80)
        
        print("\n--- CLASSIFICATION REPORT ---")
        print(classification_report(y_test, y_pred, 
                                   target_names=self.label_encoder.classes_,
                                   zero_division=0))
        
        print("\n--- DATASET STATISTICS ---")
        print(f"Total samples: {len(self.merged_df)}")
        print(f"Unique subjects: {self.merged_df['SubjectID'].nunique()}")
        print(f"Disease categories: {len(self.merged_df['Disease'].unique())}")
        print(f"Treatment types: {len(self.merged_df['Treatment'].unique())}")
        
        print("\n--- CLINICAL THRESHOLDS ---")
        for feature, values in self.thresholds.items():
            print(f"\n{feature}:")
            print(f"  Normal: {values['healthy_mean']:.2f} ± {values['healthy_std']:.2f}")
            print(f"  Threshold: {values['threshold']:.2f}")
            print(f"  With Pain: {values['pain_mean']:.2f} ± {values['pain_std']:.2f}")
        
        print("\n--- TREATMENT PROTOCOLS ---")
        disease_treatment = self.merged_df.groupby('Disease')['Treatment'].agg(
            lambda x: x.value_counts().index[0] if len(x) > 0 else 'None'
        )
        for disease, treatment in disease_treatment.items():
            print(f"  {disease}: {treatment}")
    
    def run_pipeline(self):
        self.load_all_data()
        self.explore_data_structure()
        self.prepare_training_data()
        
        if len(self.merged_df) < 10:
            print("\n✗ ERROR: Insufficient matched data")
            return
        
        X_train, X_test, y_train, y_test, y_pred = self.train_disease_model()
        treatment_model = self.train_treatment_model()
        self.visualize_results(X_train, X_test, y_train, y_test, y_pred)
        self.generate_report(y_test, y_pred)
        
        print("\n" + "=" * 80)
        print("✓ PIPELINE COMPLETED SUCCESSFULLY")
        print("=" * 80)


if __name__ == "__main__":
    print("\n" + "╔" + "═" * 78 + "╗")
    print("║" + " " * 12 + "ASTRONAUT HEALTH AI - REAL DATA ANALYSIS" + " " * 16 + "║")
    print("╚" + "═" * 78 + "╝\n")
    
    system = AstronautHealthRealDataML()
    system.run_pipeline()
