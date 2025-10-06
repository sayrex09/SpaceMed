import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

sns.set_style("whitegrid")
sns.set_palette("husl")

def analyze_dataset_statistics():
    """
    Create additional statistical visualizations of the NASA astronaut health data
    """
    
    print("Loading data for statistical analysis...")
    
    vitals = pd.read_csv('CRF_Campaign_1_Daily_Vitals/CRF_Campaign_1_Daily_Vitals_All.csv')
    medical = pd.read_csv('CRF_Campaign_1_Medical_Log/CRF_Campaign_1_Medical_Log_All.csv')
    
    fig = plt.figure(figsize=(20, 10))
    
    # Panel 1: Distribution of vital signs
    plt.subplot(2, 4, 1)
    vitals['Pulse (bpm)'].hist(bins=30, color='#3498db', edgecolor='black', alpha=0.7)
    plt.axvline(vitals['Pulse (bpm)'].mean(), color='red', linestyle='--', linewidth=2, label=f'Mean: {vitals["Pulse (bpm)"].mean():.1f}')
    plt.axvline(vitals['Pulse (bpm)'].median(), color='green', linestyle='--', linewidth=2, label=f'Median: {vitals["Pulse (bpm)"].median():.1f}')
    plt.xlabel('Pulse (bpm)')
    plt.ylabel('Frequency')
    plt.title('Pulse Rate Distribution', fontweight='bold')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Panel 2: Blood pressure distribution
    plt.subplot(2, 4, 2)
    plt.scatter(vitals['Blood Pressure, systolic'], vitals['Blood Pressure, diastolic'], 
               alpha=0.6, c=vitals['Pulse (bpm)'], cmap='coolwarm', s=50)
    plt.colorbar(label='Pulse (bpm)')
    plt.xlabel('Systolic BP (mmHg)')
    plt.ylabel('Diastolic BP (mmHg)')
    plt.title('Blood Pressure Relationship', fontweight='bold')
    plt.grid(True, alpha=0.3)
    
    # Panel 3: Temperature distribution
    plt.subplot(2, 4, 3)
    temp_data = vitals['Temperature, body (Celsius)'].dropna()
    temp_data.hist(bins=20, color='#e74c3c', edgecolor='black', alpha=0.7)
    plt.axvline(temp_data.mean(), color='blue', linestyle='--', linewidth=2, label=f'Mean: {temp_data.mean():.2f}°C')
    plt.axvline(36.5, color='red', linestyle='--', linewidth=2, label='Normal: 36.5°C')
    plt.xlabel('Temperature (°C)')
    plt.ylabel('Frequency')
    plt.title('Body Temperature Distribution', fontweight='bold')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Panel 4: Respiration rate
    plt.subplot(2, 4, 4)
    resp_data = vitals['Respiration rate (rpm)'].dropna()
    resp_counts = resp_data.value_counts().sort_index()
    resp_counts.plot(kind='bar', color='#2ecc71', edgecolor='black', alpha=0.7)
    plt.xlabel('Respiration Rate (rpm)')
    plt.ylabel('Frequency')
    plt.title('Respiration Rate Distribution', fontweight='bold')
    plt.grid(True, alpha=0.3, axis='y')
    plt.xticks(rotation=0)
    
    # Panel 5: Medication frequency
    plt.subplot(2, 4, 5)
    top_meds = medical['Medication'].value_counts().head(10)
    top_meds.plot(kind='barh', color='#9b59b6', edgecolor='black', alpha=0.7)
    plt.xlabel('Frequency')
    plt.ylabel('Medication')
    plt.title('Top 10 Medications', fontweight='bold')
    plt.grid(True, alpha=0.3, axis='x')
    
    # Panel 6: Indication categories
    plt.subplot(2, 4, 6)
    indications = medical['Indication'].value_counts()
    colors_pie = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6']
    plt.pie(indications.values, labels=indications.index, autopct='%1.1f%%', 
           colors=colors_pie, startangle=90)
    plt.title('Medical Indications', fontweight='bold')
    
    # Panel 7: Weight over time
    plt.subplot(2, 4, 7)
    weight_data = vitals[['Date', 'Weight (kg)', 'Subject']].dropna()
    weight_data['Date'] = pd.to_datetime(weight_data['Date'])
    for subject in weight_data['Subject'].unique()[:3]:
        subject_data = weight_data[weight_data['Subject'] == subject].sort_values('Date')
        plt.plot(subject_data['Date'], subject_data['Weight (kg)'], marker='o', label=subject, alpha=0.7)
    plt.xlabel('Date')
    plt.ylabel('Weight (kg)')
    plt.title('Weight Changes Over Time', fontweight='bold')
    plt.legend(title='Subject')
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    
    # Panel 8: Correlation heatmap
    plt.subplot(2, 4, 8)
    vital_features = vitals[['Pulse (bpm)', 'Blood Pressure, systolic', 
                             'Blood Pressure, diastolic', 'Respiration rate (rpm)',
                             'Temperature, body (Celsius)', 'Weight (kg)']].dropna()
    correlation = vital_features.corr()
    sns.heatmap(correlation, annot=True, fmt='.2f', cmap='coolwarm', 
               square=True, linewidths=1, cbar_kws={'label': 'Correlation'})
    plt.title('Vital Signs Correlation Matrix', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('data_statistics_analysis.png', dpi=300, bbox_inches='tight')
    print("✓ Statistical analysis saved to: data_statistics_analysis.png")
    plt.close()
    
    # Create a summary statistics table
    print("\n" + "="*70)
    print("DESCRIPTIVE STATISTICS")
    print("="*70)
    
    vital_cols = ['Pulse (bpm)', 'Blood Pressure, systolic', 'Blood Pressure, diastolic',
                  'Respiration rate (rpm)', 'Temperature, body (Celsius)', 'Weight (kg)']
    
    stats_summary = vitals[vital_cols].describe().T
    stats_summary['missing'] = vitals[vital_cols].isnull().sum()
    stats_summary['missing_%'] = (stats_summary['missing'] / len(vitals) * 100).round(1)
    
    print("\n", stats_summary.to_string())
    
    print("\n" + "="*70)
    print("DATA QUALITY METRICS")
    print("="*70)
    
    quality_metrics = {
        'Total Records': len(vitals),
        'Unique Subjects': vitals['Subject'].nunique(),
        'Date Range': f"{vitals['Date'].min()} to {vitals['Date'].max()}",
        'Complete Cases': vitals[vital_cols].dropna().shape[0],
        'Completeness': f"{(vitals[vital_cols].dropna().shape[0] / len(vitals) * 100):.1f}%"
    }
    
    for key, value in quality_metrics.items():
        print(f"  {key:.<30} {value}")
    
    print("\n" + "="*70)
    print("MEDICAL LOG SUMMARY")
    print("="*70)
    
    med_stats = {
        'Total Medication Records': len(medical),
        'Unique Medications': medical['Medication'].nunique(),
        'Unique Indications': medical['Indication'].nunique(),
        'Most Common Medication': medical['Medication'].mode()[0],
        'Most Common Indication': medical['Indication'].mode()[0]
    }
    
    for key, value in med_stats.items():
        print(f"  {key:.<30} {value}")
    
    print("\n" + "="*70)
    print("CLINICAL INSIGHTS")
    print("="*70)
    
    insights = []
    
    # Check for outliers
    pulse_mean = vitals['Pulse (bpm)'].mean()
    pulse_std = vitals['Pulse (bpm)'].std()
    high_pulse = vitals[vitals['Pulse (bpm)'] > pulse_mean + 2*pulse_std]
    if len(high_pulse) > 0:
        insights.append(f"• {len(high_pulse)} cases with abnormally high pulse (>{pulse_mean + 2*pulse_std:.1f} bpm)")
    
    # Check temperature
    temp_data = vitals['Temperature, body (Celsius)'].dropna()
    fever_cases = temp_data[temp_data > 37.5]
    if len(fever_cases) > 0:
        insights.append(f"• {len(fever_cases)} cases with potential fever (>37.5°C)")
    
    # Check BP
    hypertension = vitals[(vitals['Blood Pressure, systolic'] > 140) | 
                         (vitals['Blood Pressure, diastolic'] > 90)]
    if len(hypertension) > 0:
        insights.append(f"• {len(hypertension)} cases with elevated blood pressure")
    
    # Weight changes
    weight_data = vitals[['Subject', 'Weight (kg)']].dropna()
    for subject in weight_data['Subject'].unique():
        subject_weights = weight_data[weight_data['Subject'] == subject]['Weight (kg)']
        if len(subject_weights) > 1:
            weight_change = subject_weights.max() - subject_weights.min()
            if weight_change > 5:
                insights.append(f"• Subject {subject}: {weight_change:.1f} kg weight change")
    
    for insight in insights[:10]:
        print(f"  {insight}")
    
    print("\n✓ Analysis completed!")


if __name__ == "__main__":
    print("\n")
    print("╔" + "═"*68 + "╗")
    print("║" + " "*15 + "NASA ASTRONAUT DATA - STATISTICAL ANALYSIS" + " "*11 + "║")
    print("╚" + "═"*68 + "╝")
    print("\n")
    
    analyze_dataset_statistics()
