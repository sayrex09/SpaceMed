import warnings
warnings.filterwarnings("ignore", category=FutureWarning)

import dash
from dash import dcc, html, Output, Input, State
import dash_bootstrap_components as dbc
import plotly.graph_objs as go
import pandas as pd
import numpy as np
import datetime
import json
import time

# -----------------------
# Configuración general - Parámetros NASA para Astronautas
# -----------------------
SAMPLE_INTERVAL_MS = 1000  # 1 segundo
BUFFER_SIZE = 120
ANOMALY_ZSCORE = 2.5  # Más sensible para detección temprana

# Parámetros de signos vitales según NASA Standards
# Ritmo Cardíaco (Heart Rate)
HR_REST_LOW, HR_REST_HIGH = 60, 100  # Reposo normal
HR_EXERCISE_HIGH = 180  # Límite ejercicio
HR_ALERT_LOW, HR_ALERT_HIGH = 50, 180  # Rangos de alerta

# Presión Arterial (Blood Pressure)
BP_SYSTOLIC_NORMAL = 120
BP_DIASTOLIC_NORMAL = 80
BP_SYSTOLIC_LOW, BP_SYSTOLIC_HIGH = 90, 140
BP_DIASTOLIC_LOW, BP_DIASTOLIC_HIGH = 60, 90

# Oxigenación (SpO2)
SPO2_NORMAL_LOW, SPO2_NORMAL_HIGH = 95, 100
SPO2_ALERT_LOW = 92  # Alerta por hipoxia

# Consumo de O2 (kg/día para 82kg)
O2_CONSUMPTION_NOMINAL = 0.89
O2_CONSUMPTION_LOW, O2_CONSUMPTION_HIGH = 0.61, 1.08
O2_CONSUMPTION_ALERT_HIGH = 1.2  # Sobre-esfuerzo

# Producción de CO2 (kg/día)
CO2_PRODUCTION_NOMINAL = 1.08
CO2_PRODUCTION_LOW, CO2_PRODUCTION_HIGH = 0.74, 1.31
CO2_ENVIRONMENTAL_ALERT = 0.5  # % ppCO2 ambiental

# Radiación (mSv)
RADIATION_NOMINAL_DAILY = 0.5  # Marte
RADIATION_MONTHLY_LIMIT = 250  # 30 días
RADIATION_ALERT_DAILY = 50  # mSv/mes
RADIATION_SPE_ALERT = 100  # Picos SPE

# Capacidad Aeróbica (VO2max ml/min/kg)
VO2MAX_NORMAL = 32.9  # Microgravedad
VO2MAX_SURFACE = 36.5  # Superficie
VO2MAX_DECREMENT_THRESHOLD = 0.20  # 20% decremento
VO2MAX_ALERT_LOW = 30  # Riesgo EVA

# Agua Total (Intake/Output)
WATER_TOTAL_NOMINAL = 4.53  # kg/día
WATER_POTABLE_NOMINAL = 2.79  # kg/día
WATER_TOTAL_LOW, WATER_TOTAL_HIGH = 3.37, 5.69
WATER_POTABLE_MIN = 2.5  # L mínimo potable
WATER_ALERT_LOW = 2.5  # Deshidratación

# Comida (Solids/Calorías)
FOOD_SOLIDS_NOMINAL = 0.80  # kg/día
FOOD_CALORIES_LOW, FOOD_CALORIES_HIGH = 2000, 3000  # kcal/día
FOOD_SOLIDS_LOW, FOOD_SOLIDS_HIGH = 0.54, 0.96
FOOD_CALORIES_ALERT_LOW = 1800  # Fatiga

# Orina Output
URINE_NOMINAL = 1.40  # kg/día
URINE_LOW, URINE_HIGH = 1.0, 2.0
URINE_ALERT_LOW = 1.0  # Deshidratación
URINE_ALERT_HIGH = 2.5  # Diuresis excesiva

# Densidad Mineral Ósea (BMD)
BMD_TSCORE_MIN = -1.0  # Pre-misión
BMD_HIP_SPINE_MIN = 95  # % in-misión
BMD_LOSS_MAX_MONTHLY = 2  # % pérdida máxima mensual
BMD_LOSS_MAX_TOTAL = 5  # % pérdida total máxima
BMD_ALERT_MONTHLY = 2  # Alerta pérdida mensual
BMD_ALERT_TOTAL = 5  # Alerta pérdida total

# Calidad Aire (ppO2/ppCO2)
AIR_O2_LOW, AIR_O2_HIGH = 19.5, 23.1  # %
AIR_CO2_MAX = 0.5  # %
AIR_VENTILATION_LOW, AIR_VENTILATION_HIGH = 0.076, 0.2  # m/s
AIR_CO2_ALERT = 0.5  # Falla scrubber

# Temperatura/Humedad
TEMP_LOW, TEMP_HIGH = 18, 27  # °C
HUMIDITY_LOW, HUMIDITY_HIGH = 25, 75  # %
TEMP_ALERT_LOW = 15  # Hipotermia
TEMP_ALERT_HIGH = 30  # Estrés térmico

# Calidad Agua (SWEGs compliance)
WATER_QUALITY_SAFE = True  # Cumple SWEGs
WATER_CONTAMINANT_LIMIT = 0  # Límite contaminantes

# -----------------------
# Simulación de datos
# -----------------------
def simulate_vitals(prev):
    """Genera signos vitales simulados para astronautas según parámetros NASA."""
    t = datetime.datetime.now(datetime.timezone.utc)
    
    # Valores base (usar previos si existen, sino valores nominales)
    if prev is None:
        hr_base = 80  # Entre 60-100 para reposo
        spo2_base = 97  # 95-100% normal
        bp_systolic_base = 120
        bp_diastolic_base = 80
        o2_consumption_base = O2_CONSUMPTION_NOMINAL
        co2_production_base = CO2_PRODUCTION_NOMINAL
        radiation_base = RADIATION_NOMINAL_DAILY
        vo2max_base = VO2MAX_NORMAL
    else:
        hr_base = prev["hr"]
        spo2_base = prev["spo2"]
        bp_systolic_base = prev["bp_systolic"]
        bp_diastolic_base = prev["bp_diastolic"]
        o2_consumption_base = prev["o2_consumption"]
        co2_production_base = prev["co2_production"]
        radiation_base = prev["radiation"]
        vo2max_base = prev["vo2max"]

    # Simulación con variabilidad natural
    hr = hr_base + np.random.normal(0, 2.0)
    spo2 = spo2_base + np.random.normal(0, 0.3)
    bp_systolic = bp_systolic_base + np.random.normal(0, 3.0)
    bp_diastolic = bp_diastolic_base + np.random.normal(0, 2.0)
    o2_consumption = o2_consumption_base + np.random.normal(0, 0.05)
    co2_production = co2_production_base + np.random.normal(0, 0.05)
    radiation = radiation_base + np.random.normal(0, 0.02)
    vo2max = vo2max_base + np.random.normal(0, 0.5)
    
    # ECG simulado (onda sinusoidal)
    ecg_val = np.sin(time.time()*2*np.pi*1.2) + np.random.normal(0, 0.05)

    # Simular nuevos parámetros
    water_total = WATER_TOTAL_NOMINAL + np.random.normal(0, 0.2)
    water_potable = WATER_POTABLE_NOMINAL + np.random.normal(0, 0.1)
    food_solids = FOOD_SOLIDS_NOMINAL + np.random.normal(0, 0.05)
    food_calories = np.random.uniform(FOOD_CALORIES_LOW, FOOD_CALORIES_HIGH)
    urine_output = URINE_NOMINAL + np.random.normal(0, 0.1)
    bmd_hip = BMD_HIP_SPINE_MIN + np.random.normal(0, 1.0)
    bmd_spine = BMD_HIP_SPINE_MIN + np.random.normal(0, 1.0)
    air_o2 = np.random.uniform(AIR_O2_LOW, AIR_O2_HIGH)
    air_co2 = np.random.uniform(0, AIR_CO2_MAX)
    air_ventilation = np.random.uniform(AIR_VENTILATION_LOW, AIR_VENTILATION_HIGH)
    temperature = np.random.uniform(TEMP_LOW, TEMP_HIGH)
    humidity = np.random.uniform(HUMIDITY_LOW, HUMIDITY_HIGH)
    water_quality = WATER_QUALITY_SAFE

    # Anomalías aleatorias específicas para astronautas (1% probabilidad)
    if np.random.rand() < 0.01:
        choice = np.random.choice(["tachy", "brady", "hypox", "hypotension", "o2_overconsumption", 
                                 "radiation_spike", "vo2_decline", "fever", "stress", "hypertension", "air_failure"])
        
        if choice == "tachy":
            hr += np.random.uniform(30, 50)  # Taquicardia por estrés
        elif choice == "brady":
            hr -= np.random.uniform(15, 25)  # Bradicardia en microgravedad
        elif choice == "hypox":
            spo2 -= np.random.uniform(5, 10)  # Hipoxia por CO2 alto
        elif choice == "hypotension":
            bp_systolic -= np.random.uniform(15, 25)  # Hipotensión ortostática
            bp_diastolic -= np.random.uniform(8, 15)
        elif choice == "o2_overconsumption":
            o2_consumption += np.random.uniform(0.1, 0.3)  # Sobre-esfuerzo
        elif choice == "radiation_spike":
            radiation += np.random.uniform(10, 50)  # Pico de radiación SPE
        elif choice == "vo2_decline":
            vo2max -= np.random.uniform(2, 5)  # Pérdida de capacidad aeróbica
        elif choice == "fever":
            temperature += np.random.uniform(2, 4)  # Fiebre
        elif choice == "stress":
            hr += np.random.uniform(20, 40)  # Estrés (taquicardia + otros síntomas)
            spo2 -= np.random.uniform(2, 5)
        elif choice == "hypertension":
            bp_systolic += np.random.uniform(20, 40)  # Hipertensión
            bp_diastolic += np.random.uniform(10, 20)
        elif choice == "air_failure":
            air_o2 -= np.random.uniform(2, 5)  # Falla del sistema de aire
            air_co2 += np.random.uniform(0.1, 0.3)

    return {
        "timestamp": t,
        "hr": float(np.clip(hr, 30, 200)),
        "spo2": float(np.clip(spo2, 85, 100)),
        "bp_systolic": float(np.clip(bp_systolic, 70, 160)),
        "bp_diastolic": float(np.clip(bp_diastolic, 40, 100)),
        "o2_consumption": float(np.clip(o2_consumption, 0.4, 1.5)),
        "co2_production": float(np.clip(co2_production, 0.5, 1.5)),
        "radiation": float(max(0, radiation)),
        "vo2max": float(np.clip(vo2max, 20, 45)),
        "ecg": float(ecg_val),
        # Nuevos parámetros AstroMed AI
        "water_total": float(np.clip(water_total, 2.0, 6.0)),
        "water_potable": float(np.clip(water_potable, 2.0, 3.5)),
        "food_solids": float(np.clip(food_solids, 0.3, 1.2)),
        "food_calories": float(np.clip(food_calories, 1500, 3500)),
        "urine_output": float(np.clip(urine_output, 0.5, 3.0)),
        "bmd_hip": float(np.clip(bmd_hip, 90, 100)),
        "bmd_spine": float(np.clip(bmd_spine, 90, 100)),
        "air_o2": float(np.clip(air_o2, 18, 25)),
        "air_co2": float(np.clip(air_co2, 0, 1.0)),
        "air_ventilation": float(np.clip(air_ventilation, 0.05, 0.25)),
        "temperature": float(np.clip(temperature, 10, 35)),
        "humidity": float(np.clip(humidity, 20, 80)),
        "water_quality": water_quality
    }

# -----------------------
# DataFrame inicial
# -----------------------
def initialize_dataframe():
    """Inicializa el DataFrame con datos simulados."""
    df = pd.DataFrame(columns=[
        "timestamp", "hr", "spo2", "bp_systolic", "bp_diastolic", 
        "o2_consumption", "co2_production", "radiation", "vo2max", "ecg",
        # Nuevos parámetros AstroMed AI
        "water_total", "water_potable", "food_solids", "food_calories",
        "urine_output", "bmd_hip", "bmd_spine", "air_o2", "air_co2",
        "air_ventilation", "temperature", "humidity", "water_quality"
    ])
    
    # Generar datos iniciales de forma más eficiente
    data_list = []
    prev = None
    for _ in range(60):
        new = simulate_vitals(prev)
        data_list.append(new)
        prev = new
    
    df = pd.concat([df, pd.DataFrame(data_list)], ignore_index=True)
    return df

df = initialize_dataframe()

alerts = []

# -----------------------
# Detección de anomalías
# -----------------------
def detect_anomaly(buffer: pd.DataFrame):
    """Detección de anomalías para astronautas según estándares NASA con AstroMed AI."""
    result = {
        "hr_anomaly": False, "spo2_anomaly": False, "bp_anomaly": False,
        "o2_anomaly": False, "co2_anomaly": False, "radiation_anomaly": False,
        "vo2max_anomaly": False, "water_anomaly": False, "food_anomaly": False,
        "urine_anomaly": False, "bmd_anomaly": False, "air_anomaly": False,
        "temp_anomaly": False, "water_quality_anomaly": False,
        "reason": [], "alert_types": [], "astro_med_decisions": [],
        "auto_actions": [], "priority_level": "normal", "immediate_response": False
    }
    
    if buffer.empty:
        return result

    # Obtener valores actuales con validación
    latest = buffer.iloc[-1]
    
    # Validar que los datos no sean nulos o NaN
    try:
        # Parámetros básicos
        hr = float(latest["hr"]) if pd.notna(latest["hr"]) else 80.0
        spo2 = float(latest["spo2"]) if pd.notna(latest["spo2"]) else 97.0
        bp_systolic = float(latest["bp_systolic"]) if pd.notna(latest["bp_systolic"]) else 120.0
        bp_diastolic = float(latest["bp_diastolic"]) if pd.notna(latest["bp_diastolic"]) else 80.0
        o2_consumption = float(latest["o2_consumption"]) if pd.notna(latest["o2_consumption"]) else 0.89
        co2_production = float(latest["co2_production"]) if pd.notna(latest["co2_production"]) else 1.08
        radiation = float(latest["radiation"]) if pd.notna(latest["radiation"]) else 0.5
        vo2max = float(latest["vo2max"]) if pd.notna(latest["vo2max"]) else 32.9
        
        # Nuevos parámetros AstroMed AI
        water_total = float(latest["water_total"]) if pd.notna(latest["water_total"]) else 4.53
        water_potable = float(latest["water_potable"]) if pd.notna(latest["water_potable"]) else 2.79
        food_solids = float(latest["food_solids"]) if pd.notna(latest["food_solids"]) else 0.80
        food_calories = float(latest["food_calories"]) if pd.notna(latest["food_calories"]) else 2500
        urine_output = float(latest["urine_output"]) if pd.notna(latest["urine_output"]) else 1.40
        bmd_hip = float(latest["bmd_hip"]) if pd.notna(latest["bmd_hip"]) else 95.0
        bmd_spine = float(latest["bmd_spine"]) if pd.notna(latest["bmd_spine"]) else 95.0
        air_o2 = float(latest["air_o2"]) if pd.notna(latest["air_o2"]) else 21.3
        air_co2 = float(latest["air_co2"]) if pd.notna(latest["air_co2"]) else 0.3
        air_ventilation = float(latest["air_ventilation"]) if pd.notna(latest["air_ventilation"]) else 0.138
        temperature = float(latest["temperature"]) if pd.notna(latest["temperature"]) else 22.5
        humidity = float(latest["humidity"]) if pd.notna(latest["humidity"]) else 50.0
        water_quality = latest["water_quality"] if pd.notna(latest["water_quality"]) else True
    except (ValueError, TypeError):
        # Si hay error en la conversión, usar valores por defecto
        hr, spo2, bp_systolic, bp_diastolic = 80.0, 97.0, 120.0, 80.0
        o2_consumption, co2_production, radiation, vo2max = 0.89, 1.08, 0.5, 32.9
        water_total, water_potable, food_solids, food_calories = 4.53, 2.79, 0.80, 2500
        urine_output, bmd_hip, bmd_spine = 1.40, 95.0, 95.0
        air_o2, air_co2, air_ventilation = 21.3, 0.3, 0.138
        temperature, humidity, water_quality = 22.5, 50.0, True

    # Calcular Z-scores para detección estadística
    def safe_zscore(series, value):
        try:
            return (value - series.mean()) / series.std(ddof=0) if series.std() > 0 else 0
        except:
            return 0

    hr_z = safe_zscore(buffer["hr"].astype(float), hr)
    spo2_z = safe_zscore(buffer["spo2"].astype(float), spo2)
    bp_systolic_z = safe_zscore(buffer["bp_systolic"].astype(float), bp_systolic)
    o2_z = safe_zscore(buffer["o2_consumption"].astype(float), o2_consumption)
    radiation_z = safe_zscore(buffer["radiation"].astype(float), radiation)
    vo2max_z = safe_zscore(buffer["vo2max"].astype(float), vo2max)

    # Detección de anomalías específicas para astronautas - NASA Mission Control Style

    # 1. Ritmo Cardíaco
    if hr < HR_ALERT_LOW or hr > HR_ALERT_HIGH or abs(hr_z) >= ANOMALY_ZSCORE:
        result["hr_anomaly"] = True
        if hr > HR_ALERT_HIGH:
            result["reason"].append(f"ALERT: TACHYCARDIA DETECTED - HR {hr:.1f} BPM (LIMIT: {HR_ALERT_HIGH})")
            result["alert_types"].append({"type": "cardiac", "subtype": "tachycardia", "severity": "high"})
        elif hr < HR_ALERT_LOW:
            result["reason"].append(f"ALERT: BRADYCARDIA DETECTED - HR {hr:.1f} BPM (LIMIT: {HR_ALERT_LOW})")
            result["alert_types"].append({"type": "cardiac", "subtype": "bradycardia", "severity": "high"})
        else:
            result["reason"].append(f"WARNING: ABNORMAL HR PATTERN - {hr:.1f} BPM (z={hr_z:.2f})")
            result["alert_types"].append({"type": "cardiac", "subtype": "abnormal", "severity": "medium"})

    # 2. Oxigenación
    if spo2 < SPO2_ALERT_LOW or abs(spo2_z) >= ANOMALY_ZSCORE:
        result["spo2_anomaly"] = True
        result["reason"].append(f"CRITICAL: HYPOXIA DETECTED - SpO2 {spo2:.1f}% (CRITICAL: <{SPO2_ALERT_LOW}%)")
        result["alert_types"].append({"type": "respiratory", "subtype": "hypoxia", "severity": "critical"})

    # 3. Presión Arterial
    if (bp_systolic < BP_SYSTOLIC_LOW or bp_systolic > BP_SYSTOLIC_HIGH or 
        bp_diastolic < BP_DIASTOLIC_LOW or bp_diastolic > BP_DIASTOLIC_HIGH or
        abs(bp_systolic_z) >= ANOMALY_ZSCORE):
        result["bp_anomaly"] = True
        if bp_systolic < BP_SYSTOLIC_LOW or bp_diastolic < BP_DIASTOLIC_LOW:
            result["reason"].append(f"ALERT: ORTHOSTATIC HYPOTENSION - BP {bp_systolic:.0f}/{bp_diastolic:.0f} mmHg")
            result["alert_types"].append({"type": "cardiovascular", "subtype": "hypotension", "severity": "high"})
        else:
            result["reason"].append(f"WARNING: ELEVATED BP - {bp_systolic:.0f}/{bp_diastolic:.0f} mmHg")
            result["alert_types"].append({"type": "cardiovascular", "subtype": "hypertension", "severity": "medium"})

    # 4. Consumo de O2
    if o2_consumption > O2_CONSUMPTION_ALERT_HIGH or abs(o2_z) >= ANOMALY_ZSCORE:
        result["o2_anomaly"] = True
        result["reason"].append(f"WARNING: O2 OVERCONSUMPTION - {o2_consumption:.2f} kg/day (LIMIT: {O2_CONSUMPTION_ALERT_HIGH})")
        result["alert_types"].append({"type": "metabolic", "subtype": "o2_overconsumption", "severity": "medium"})

    # 5. Producción de CO2
    if co2_production > CO2_PRODUCTION_HIGH:
        result["co2_anomaly"] = True
        result["reason"].append(f"WARNING: ELEVATED CO2 PRODUCTION - {co2_production:.2f} kg/day")
        result["alert_types"].append({"type": "metabolic", "subtype": "co2_elevated", "severity": "medium"})

    # 6. Radiación
    if radiation > RADIATION_ALERT_DAILY or abs(radiation_z) >= ANOMALY_ZSCORE:
        result["radiation_anomaly"] = True
        if radiation > RADIATION_SPE_ALERT:
            result["reason"].append(f"CRITICAL: SPE RADIATION SPIKE - {radiation:.1f} mSv (IMMEDIATE ACTION REQUIRED)")
            result["alert_types"].append({"type": "radiation", "subtype": "spe_spike", "severity": "critical"})
        else:
            result["reason"].append(f"WARNING: ELEVATED RADIATION - {radiation:.1f} mSv/day")
            result["alert_types"].append({"type": "radiation", "subtype": "elevated", "severity": "medium"})

    # 7. Capacidad Aeróbica (VO2max)
    if vo2max < VO2MAX_ALERT_LOW or abs(vo2max_z) >= ANOMALY_ZSCORE:
        result["vo2max_anomaly"] = True
        decrement = ((VO2MAX_NORMAL - vo2max) / VO2MAX_NORMAL) * 100
        result["reason"].append(f"ALERT: VO2MAX DECLINE - {vo2max:.1f} ml/min/kg ({decrement:.1f}% LOSS)")
        result["alert_types"].append({"type": "fitness", "subtype": "vo2_decline", "severity": "high"})
        if decrement > 20:
            result["astro_med_decisions"].append("INTENSIFICAR CONTRAMEDIDAS: Ejercicio aeróbico guiado, evaluar BMD correlacionada; si persiste, abortar EVA")

    # 8. Agua Total (Intake/Output) - AstroMed AI Decision
    if water_potable < WATER_ALERT_LOW or water_total < WATER_TOTAL_LOW:
        result["water_anomaly"] = True
        result["reason"].append(f"CRITICAL: DEHYDRATION RISK - Water intake {water_potable:.2f}L (MIN: {WATER_ALERT_LOW}L)")
        result["alert_types"].append({"type": "hydration", "subtype": "dehydration", "severity": "critical"})
        result["astro_med_decisions"].append("DISPENSAR ELECTROLITOS/ORALES: Monitorear orina; hidratar automáticamente, elevar piernas virtualmente guiado")
    elif water_total > WATER_TOTAL_HIGH:
        result["water_anomaly"] = True
        result["reason"].append(f"WARNING: OVERHYDRATION - Water intake {water_total:.2f}kg (MAX: {WATER_TOTAL_HIGH}kg)")
        result["alert_types"].append({"type": "hydration", "subtype": "overhydration", "severity": "medium"})
        result["astro_med_decisions"].append("EVALUAR SOBRECARGA RENAL: Ajustar ingesta de líquidos, monitorear función renal")

    # 9. Comida (Solids/Calorías) - AstroMed AI Decision
    if food_calories < FOOD_CALORIES_ALERT_LOW or food_solids < FOOD_SOLIDS_LOW:
        result["food_anomaly"] = True
        result["reason"].append(f"ALERT: NUTRITION DEFICIT - Calories {food_calories:.0f} kcal, Solids {food_solids:.2f}kg")
        result["alert_types"].append({"type": "nutrition", "subtype": "deficit", "severity": "high"})
        result["astro_med_decisions"].append("OFRECER ALIMENTOS PREFERIDOS VIA IA: Evaluar psicológico; dispensar suplementos nutricionales")
    elif food_solids > FOOD_SOLIDS_HIGH:
        result["food_anomaly"] = True
        result["reason"].append(f"WARNING: OVERCONSUMPTION - Solids {food_solids:.2f}kg (MAX: {FOOD_SOLIDS_HIGH}kg)")
        result["alert_types"].append({"type": "nutrition", "subtype": "overconsumption", "severity": "medium"})
        result["astro_med_decisions"].append("MONITOREAR PESO/GLICEMIA: Evaluar riesgo obesidad, ajustar dieta")

    # 10. Orina Output - AstroMed AI Decision
    if urine_output < URINE_ALERT_LOW:
        result["urine_anomaly"] = True
        result["reason"].append(f"CRITICAL: RENAL INSUFFICIENCY - Urine output {urine_output:.2f}kg (MIN: {URINE_ALERT_LOW}kg)")
        result["alert_types"].append({"type": "renal", "subtype": "insufficiency", "severity": "critical"})
        result["astro_med_decisions"].append("HIDRATAR IV SI POSIBLE: Diagnosticar causa, monitorear función renal")
    elif urine_output > URINE_ALERT_HIGH:
        result["urine_anomaly"] = True
        result["reason"].append(f"WARNING: EXCESSIVE DIURESIS - Urine output {urine_output:.2f}kg (MAX: {URINE_ALERT_HIGH}kg)")
        result["alert_types"].append({"type": "renal", "subtype": "diuresis", "severity": "medium"})
        result["astro_med_decisions"].append("AJUSTAR MEDICAMENTOS: Evaluar diuréticos/radiación, monitorear electrolitos")

    # 11. Densidad Mineral Ósea (BMD) - AstroMed AI Decision
    bmd_loss_hip = ((BMD_HIP_SPINE_MIN - bmd_hip) / BMD_HIP_SPINE_MIN) * 100
    bmd_loss_spine = ((BMD_HIP_SPINE_MIN - bmd_spine) / BMD_HIP_SPINE_MIN) * 100
    if bmd_loss_hip > BMD_ALERT_MONTHLY or bmd_loss_spine > BMD_ALERT_MONTHLY:
        result["bmd_anomaly"] = True
        result["reason"].append(f"ALERT: BMD ACCELERATED LOSS - Hip: {bmd_hip:.1f}%, Spine: {bmd_spine:.1f}%")
        result["alert_types"].append({"type": "bone", "subtype": "loss", "severity": "high"})
        result["astro_med_decisions"].append("PRESCRIBIR BIFOSFONATOS/EJERCICIO RESISTIVO: Limitar EVAs; post-misión, recondicionar a baseline")

    # 12. Calidad Aire (ppO2/ppCO2) - AstroMed AI Decision
    if air_co2 > AIR_CO2_ALERT or air_o2 < AIR_O2_LOW:
        result["air_anomaly"] = True
        result["reason"].append(f"CRITICAL: AIR QUALITY FAILURE - O2: {air_o2:.1f}%, CO2: {air_co2:.1f}%")
        result["alert_types"].append({"type": "environmental", "subtype": "air_quality", "severity": "critical"})
        result["astro_med_decisions"].append("ACTIVAR BACKUP ECLSS: Máscaras O2; evaluar síntomas (dolor cabeza), ventilación extra")

    # 13. Temperatura/Humedad - AstroMed AI Decision
    if temperature > TEMP_ALERT_HIGH:
        result["temp_anomaly"] = True
        result["reason"].append(f"CRITICAL: THERMAL STRESS - Temperature {temperature:.1f}°C (MAX: {TEMP_ALERT_HIGH}°C)")
        result["alert_types"].append({"type": "environmental", "subtype": "thermal_stress", "severity": "critical"})
        result["astro_med_decisions"].append("ENFRIAR HÁBITAT: Hidratar crew; activar sistemas de refrigeración")
    elif temperature < TEMP_ALERT_LOW:
        result["temp_anomaly"] = True
        result["reason"].append(f"ALERT: HYPOTHERMIA RISK - Temperature {temperature:.1f}°C (MIN: {TEMP_ALERT_LOW}°C)")
        result["alert_types"].append({"type": "environmental", "subtype": "hypothermia", "severity": "high"})
        result["astro_med_decisions"].append("CALENTAR HÁBITAT: Monitorear hipotermia, activar calefacción")

    # 14. Calidad Agua - AstroMed AI Decision
    if not water_quality:
        result["water_quality_anomaly"] = True
        result["reason"].append("CRITICAL: WATER CONTAMINATION - Contaminantes >límite SWEGs")
        result["alert_types"].append({"type": "environmental", "subtype": "water_contamination", "severity": "critical"})
        result["astro_med_decisions"].append("PURIFICAR EXTRA: Notificar crew no consumir; dispensar agua reserva, diagnosticar fuente")

    # Sistema de respuesta automática inteligente
    auto_actions, priority, immediate = determine_auto_actions(
        hr, spo2, temperature, bp_systolic, radiation, vo2max, air_o2, air_co2
    )
    
    result["auto_actions"] = auto_actions
    result["priority_level"] = priority
    result["immediate_response"] = immediate
    
    # Si hay acciones automáticas, agregar al resultado
    if auto_actions:
        result["reason"].extend(auto_actions)
        # Determinar severidad basada en prioridad
        if priority == "critical":
            result["alert_types"].append({"type": "emergency", "subtype": "auto_response", "severity": "critical"})
        elif priority == "high":
            result["alert_types"].append({"type": "emergency", "subtype": "auto_response", "severity": "high"})
        else:
            result["alert_types"].append({"type": "emergency", "subtype": "auto_response", "severity": "medium"})

    return result

def determine_auto_actions(hr, spo2, temperature, bp_systolic, radiation, vo2max, air_o2, air_co2):
    """Determina acciones automáticas basadas en valores críticos detectados."""
    actions = []
    priority = "normal"
    immediate = False
    
    # Detección de patrones críticos específicos
    if hr > 100 or spo2 < 92 or temperature > 38:
        if hr > 100 and spo2 < 92:
            actions.append("🚨 CRITICAL: Estrés cardiovascular + Hipoxia - ACTIVAR PROTOCOLO DE EMERGENCIA")
            actions.append("💉 ADMINISTRAR: Oxígeno suplementario inmediato")
            actions.append("📞 NOTIFICAR: Equipo médico de emergencia")
            priority = "critical"
            immediate = True
        elif temperature > 38:
            actions.append("🌡️ FIEBRE DETECTADA: Temperatura elevada - Monitorear signos vitales")
            actions.append("💊 ADMINISTRAR: Antipiréticos si es necesario")
            actions.append("❄️ ENFRIAR: Ajustar temperatura del hábitat")
            priority = "high"
        elif hr > 100:
            actions.append("💓 TAQUICARDIA: Frecuencia cardíaca elevada - Evaluar estrés")
            actions.append("🧘 RECOMENDAR: Técnicas de relajación")
            priority = "medium"
        elif spo2 < 92:
            actions.append("🫁 HIPOXIA: Saturación de oxígeno baja - Verificar sistema ECLSS")
            actions.append("💨 ADMINISTRAR: Oxígeno suplementario")
            priority = "high"
    
    # Detección de presión arterial anormal
    if bp_systolic > 140 or bp_systolic < 90:
        if bp_systolic > 140:
            actions.append("🔴 HIPERTENSIÓN: Presión arterial elevada - Monitorear continuamente")
            actions.append("💊 EVALUAR: Necesidad de antihipertensivos")
            priority = "high" if priority == "normal" else priority
        else:
            actions.append("🔵 HIPOTENSIÓN: Presión arterial baja - Verificar hidratación")
            actions.append("💧 ADMINISTRAR: Fluidos intravenosos si es necesario")
            priority = "high" if priority == "normal" else priority
    
    # Detección de radiación crítica
    if radiation > 50:
        actions.append("☢️ RADIACIÓN ELEVADA: Nivel de radiación peligroso")
        actions.append("🏠 REFUGIO: Dirigir a área blindada inmediatamente")
        actions.append("📡 ALERTAR: Centro de control de misión")
        priority = "critical"
        immediate = True
    
    # Detección de problemas ambientales
    if air_o2 < 19.5 or air_co2 > 0.5:
        actions.append("🌬️ FALLA AMBIENTAL: Calidad del aire comprometida")
        actions.append("🔧 REPARAR: Activar sistemas de respaldo ECLSS")
        actions.append("🫁 MÁSCARAS: Distribuir máscaras de oxígeno")
        priority = "critical" if priority == "normal" else priority
        immediate = True
    
    # Detección de capacidad aeróbica crítica
    if vo2max < 30:
        actions.append("💪 CAPACIDAD AERÓBICA CRÍTICA: Riesgo para EVA")
        actions.append("🚫 CANCELAR: Actividades extravehiculares")
        actions.append("🏃 INTENSIFICAR: Programa de ejercicio aeróbico")
        priority = "high" if priority == "normal" else priority
    
    return actions, priority, immediate

def get_alert_style(alert_type, subtype):
    """Obtiene el estilo específico para cada tipo de alerta."""
    if alert_type in alert_colors and subtype in alert_colors[alert_type]:
        return alert_colors[alert_type][subtype]
    return {"color": "#ff4444", "bg": "#2d1b1b", "border": "#ff0000", "icon": "⚠️"}

def create_alert_component(alert_type, subtype, message, severity):
    """Crea un componente de alerta con estilo específico."""
    style = get_alert_style(alert_type, subtype)
    
    # Estilo base para la alerta
    alert_style = {
        "backgroundColor": style["bg"],
        "border": f"2px solid {style['border']}",
        "borderRadius": "8px",
        "padding": "15px",
        "margin": "10px 0",
        "color": style["color"],
        "fontFamily": "'Courier New', monospace",
        "fontSize": "14px",
        "boxShadow": f"0 0 15px {style['border']}40"
    }
    
    # Efecto de parpadeo para alertas críticas
    if style.get("blink", False):
        alert_style["animation"] = "blink 1s infinite"
    
    # Icono y mensaje
    icon = style["icon"]
    severity_text = {
        "critical": "🚨 CRITICAL",
        "high": "⚠️ HIGH",
        "medium": "⚡ MEDIUM",
        "low": "ℹ️ LOW"
    }.get(severity, "⚠️ UNKNOWN")
    
    return html.Div([
        html.Div([
            html.Span(f"{icon} {severity_text}", style={"fontWeight": "bold", "fontSize": "16px"}),
            html.Span(f" [{alert_type.upper()}]", style={"color": "#aaaaaa", "fontSize": "12px", "marginLeft": "10px"})
        ], style={"marginBottom": "8px"}),
        html.Div(message, style={"fontSize": "13px", "lineHeight": "1.4"})
    ], style=alert_style)

def intervene(alert_info):
    ts = datetime.datetime.now(datetime.timezone.utc).isoformat()
    entry = {"timestamp": ts, **alert_info}
    alerts.insert(0, entry)
    print("⚠️ INTERVENCIÓN:", json.dumps(entry))

# -----------------------
# Interfaz Dash - NASA Mission Control Style
# -----------------------
external_stylesheets = [dbc.themes.DARKLY]
app = dash.Dash(__name__, external_stylesheets=external_stylesheets)
server = app.server

# CSS personalizado para animaciones de alertas
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            @keyframes blink {
                0%, 50% { opacity: 1; }
                51%, 100% { opacity: 0.3; }
            }
            @keyframes pulse {
                0% { box-shadow: 0 0 15px rgba(255, 0, 0, 0.4); }
                50% { box-shadow: 0 0 25px rgba(255, 0, 0, 0.8); }
                100% { box-shadow: 0 0 15px rgba(255, 0, 0, 0.4); }
            }
            @keyframes glow {
                0%, 100% { box-shadow: 0 0 5px rgba(0, 212, 255, 0.3); }
                50% { box-shadow: 0 0 20px rgba(0, 212, 255, 0.6); }
            }
            @keyframes scan {
                0% { transform: translateX(-100%); }
                100% { transform: translateX(100%); }
            }
            .critical-alert {
                animation: pulse 2s infinite;
            }
            .glow-effect {
                animation: glow 3s ease-in-out infinite;
            }
            .scan-line {
                position: relative;
                overflow: hidden;
            }
            .scan-line::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                width: 100%;
                height: 2px;
                background: linear-gradient(90deg, transparent, #00d4ff, transparent);
                animation: scan 2s linear infinite;
            }
            .data-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
                gap: 10px;
            }
            .circular-display {
                border-radius: 50%;
                border: 2px solid #30363d;
                background: radial-gradient(circle, #161b22 0%, #0d1117 100%);
                display: flex;
                align-items: center;
                justify-content: center;
                position: relative;
            }
            .progress-bar {
                width: 100%;
                height: 8px;
                background: #21262d;
                border-radius: 4px;
                overflow: hidden;
                position: relative;
            }
            .progress-fill {
                height: 100%;
                background: linear-gradient(90deg, #00d4ff, #58a6ff);
                border-radius: 4px;
                transition: width 0.3s ease;
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

# Estilos personalizados para el tema futurista de la imagen
futuristic_styles = {
    "header": {
        "background": "linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 50%, #16213e 100%)",
        "color": "#ffffff",
        "padding": "15px",
        "borderBottom": "2px solid #00d4ff",
        "textAlign": "center",
        "fontFamily": "'Courier New', monospace",
        "boxShadow": "0 2px 10px rgba(0, 212, 255, 0.3)"
    },
    "main_panel": {
        "backgroundColor": "#0d1117",
        "border": "1px solid #21262d",
        "borderRadius": "12px",
        "boxShadow": "0 8px 32px rgba(0, 0, 0, 0.5)",
        "padding": "20px",
        "margin": "10px"
    },
    "monitor_panel": {
        "backgroundColor": "#161b22",
        "border": "2px solid #30363d",
        "borderRadius": "15px",
        "boxShadow": "inset 0 2px 10px rgba(0, 0, 0, 0.3), 0 4px 20px rgba(0, 212, 255, 0.1)",
        "padding": "15px"
    },
    "data_display": {
        "backgroundColor": "#0d1117",
        "border": "1px solid #30363d",
        "borderRadius": "8px",
        "padding": "10px",
        "color": "#f0f6fc",
        "fontFamily": "'Courier New', monospace",
        "fontSize": "12px"
    },
    "metric_large": {
        "fontSize": "28px",
        "fontWeight": "bold",
        "color": "#00d4ff",
        "fontFamily": "'Courier New', monospace",
        "textShadow": "0 0 10px rgba(0, 212, 255, 0.5)"
    },
    "metric_medium": {
        "fontSize": "18px",
        "fontWeight": "bold",
        "color": "#58a6ff",
        "fontFamily": "'Courier New', monospace"
    },
    "metric_small": {
        "fontSize": "14px",
        "fontWeight": "normal",
        "color": "#8b949e",
        "fontFamily": "'Courier New', monospace"
    },
    "status_normal": {
        "color": "#3fb950",
        "fontSize": "14px",
        "fontWeight": "bold",
        "textShadow": "0 0 5px rgba(63, 185, 80, 0.5)"
    },
    "status_warning": {
        "color": "#d29922",
        "fontSize": "14px",
        "fontWeight": "bold",
        "textShadow": "0 0 5px rgba(210, 153, 34, 0.5)"
    },
    "status_critical": {
        "color": "#f85149",
        "fontSize": "14px",
        "fontWeight": "bold",
        "textShadow": "0 0 5px rgba(248, 81, 73, 0.5)"
    },
    "glow_effect": {
        "boxShadow": "0 0 20px rgba(0, 212, 255, 0.3)",
        "border": "1px solid rgba(0, 212, 255, 0.5)"
    }
}

# Sistema de colores específicos para cada tipo de alerta NASA + AstroMed AI
alert_colors = {
    "cardiac": {
        "tachycardia": {"color": "#ff6b6b", "bg": "#2d1b1b", "border": "#ff4444", "icon": "💓"},
        "bradycardia": {"color": "#4a90e2", "bg": "#1b2d4a", "border": "#2e5bff", "icon": "💙"},
        "abnormal": {"color": "#ffaa00", "bg": "#2d241b", "border": "#ff8800", "icon": "⚠️"}
    },
    "respiratory": {
        "hypoxia": {"color": "#ff3838", "bg": "#2d1b1b", "border": "#ff0000", "icon": "🫁"},
        "normal": {"color": "#00ff88", "bg": "#1b2d1b", "border": "#00ff00", "icon": "✅"}
    },
    "cardiovascular": {
        "hypotension": {"color": "#9b59b6", "bg": "#2d1b2d", "border": "#8e44ad", "icon": "🩸"},
        "hypertension": {"color": "#e74c3c", "bg": "#2d1b1b", "border": "#c0392b", "icon": "🔴"}
    },
    "metabolic": {
        "o2_overconsumption": {"color": "#f39c12", "bg": "#2d241b", "border": "#e67e22", "icon": "💨"},
        "co2_elevated": {"color": "#16a085", "bg": "#1b2d2d", "border": "#1abc9c", "icon": "🌬️"}
    },
    "radiation": {
        "spe_spike": {"color": "#ff0000", "bg": "#2d0000", "border": "#ff0000", "icon": "☢️", "blink": True},
        "elevated": {"color": "#ff8800", "bg": "#2d1b00", "border": "#ff6600", "icon": "⚠️"}
    },
    "fitness": {
        "vo2_decline": {"color": "#e67e22", "bg": "#2d1b0b", "border": "#d35400", "icon": "💪"}
    },
    # Nuevos tipos de alerta AstroMed AI
    "hydration": {
        "dehydration": {"color": "#ff4757", "bg": "#2d1b1b", "border": "#ff0000", "icon": "💧", "blink": True},
        "overhydration": {"color": "#3742fa", "bg": "#1b1b2d", "border": "#2f3542", "icon": "🌊"}
    },
    "nutrition": {
        "deficit": {"color": "#ffa502", "bg": "#2d241b", "border": "#ff6348", "icon": "🍽️"},
        "overconsumption": {"color": "#ff6348", "bg": "#2d1b1b", "border": "#ff4757", "icon": "⚖️"}
    },
    "renal": {
        "insufficiency": {"color": "#ff4757", "bg": "#2d1b1b", "border": "#ff0000", "icon": "🫘", "blink": True},
        "diuresis": {"color": "#5f27cd", "bg": "#1b1b2d", "border": "#3742fa", "icon": "💦"}
    },
    "bone": {
        "loss": {"color": "#ff9ff3", "bg": "#2d1b2d", "border": "#ff6b9d", "icon": "🦴"}
    },
    "environmental": {
        "air_quality": {"color": "#ff0000", "bg": "#2d0000", "border": "#ff0000", "icon": "🌬️", "blink": True},
        "thermal_stress": {"color": "#ff6b35", "bg": "#2d1b0b", "border": "#ff4757", "icon": "🌡️", "blink": True},
        "hypothermia": {"color": "#3742fa", "bg": "#1b1b2d", "border": "#2f3542", "icon": "❄️"},
        "water_contamination": {"color": "#ff0000", "bg": "#2d0000", "border": "#ff0000", "icon": "💧", "blink": True}
    },
    "emergency": {
        "auto_response": {"color": "#ff0000", "bg": "#2d0000", "border": "#ff0000", "icon": "🚨", "blink": True}
    }
}

app.layout = dbc.Container(
    [
        # Top Bar - System Overview (como en la imagen)
        html.Div([
            html.Div([
                html.Span("OPEN PORT 51.98.15", style=futuristic_styles["metric_small"]),
                html.Span("SYSTEM OVERVIEW", style=futuristic_styles["metric_medium"], className="ms-3")
            ], className="d-flex justify-content-between align-items-center mb-2"),
            
            # Main waveform display
            html.Div([
                dcc.Graph(id="main-waveform", config={"displayModeBar": False}, style={"height": "80px"})
            ], className="mb-2"),
            
            # Data readouts
            html.Div([
                html.Span("454.5881", style=futuristic_styles["metric_small"], className="me-3"),
                html.Span("864.93", style=futuristic_styles["metric_small"], className="me-3"),
                html.Span("1022.65", style=futuristic_styles["metric_small"], className="me-3"),
                html.Span("58.0", style=futuristic_styles["metric_small"], className="me-3"),
                html.Span("864.11", style=futuristic_styles["metric_small"], className="me-3"),
                html.Span("1432 / I G 10", style=futuristic_styles["metric_small"], className="me-3"),
                html.Span("DURATION NO 2967", style=futuristic_styles["metric_small"], className="ms-auto"),
                html.Span(id="current-time", style=futuristic_styles["metric_small"], className="ms-3")
            ], className="d-flex justify-content-between align-items-center")
        ], style=futuristic_styles["main_panel"], className="mb-3"),
        
        # Main Content Area - 3 Column Layout
        dbc.Row([
            # Left Panel - CAM 1 Monitor
            dbc.Col([
                html.Div([
                    html.H6("CAM 1 MONITOR", style={"color": "#00d4ff", "textAlign": "center", "marginBottom": "15px"}),
                    
                    # Circular monitor display
                    html.Div([
                        html.Div([
                            html.Div("", style={
                                "width": "200px", "height": "200px", 
                                "borderRadius": "50%", "border": "3px solid #30363d",
                                "background": "radial-gradient(circle, #2d1b1b 0%, #1a0a0a 100%)",
                                "display": "flex", "alignItems": "center", "justifyContent": "center",
                                "position": "relative"
                            }, className="circular-display"),
                            html.Div("REC", style={
                                "position": "absolute", "top": "10px", "right": "10px",
                                "color": "#f85149", "fontSize": "12px", "fontWeight": "bold"
                            })
                        ], style={"position": "relative", "display": "flex", "justifyContent": "center"})
                    ], className="mb-3"),
                    
                    # Control buttons
                    html.Div([
                        dbc.Button("MENU", size="sm", color="secondary", className="me-2 mb-2"),
                        dbc.Button("3600x", size="sm", color="outline-secondary", className="me-2 mb-2"),
                        dbc.Button("N/A", size="sm", color="outline-secondary", className="me-2 mb-2"),
                        dbc.Button("8:1", size="sm", color="outline-secondary", className="me-2 mb-2"),
                        dbc.Button("4x HD", size="sm", color="outline-secondary", className="me-2 mb-2"),
                        dbc.Button("85800", size="sm", color="outline-secondary", className="me-2 mb-2"),
                        dbc.Button("", size="sm", color="danger", className="me-2 mb-2", style={"width": "30px", "height": "30px", "borderRadius": "50%"})
                    ], className="text-center"),
                    
                    # Data values
                    html.Div([
                        html.Div("26.8431", style=futuristic_styles["metric_small"], className="mb-1"),
                        html.Div("566.94", style=futuristic_styles["metric_small"], className="mb-1"),
                        html.Div("642.60", style=futuristic_styles["metric_small"], className="mb-1"),
                        html.Div("01:29:20:08", style=futuristic_styles["metric_small"], className="mb-1"),
                        html.Div("199.2491", style=futuristic_styles["metric_small"], className="mb-1"),
                        html.Div("946.6553", style=futuristic_styles["metric_small"], className="mb-1"),
                        html.Div("TA3072", style=futuristic_styles["metric_small"], className="mb-1"),
                        html.Div("28", style=futuristic_styles["metric_small"], className="mb-1"),
                        html.Div("518.4196", style=futuristic_styles["metric_small"], className="mb-1"),
                        html.Div("667.899", style=futuristic_styles["metric_small"], className="mb-1"),
                        html.Div("329.2801", style=futuristic_styles["metric_small"], className="mb-1"),
                        html.Div("946.6553", style=futuristic_styles["metric_small"], className="mb-1")
                    ], className="mt-3"),
                    
                    # Progress indicators
                    html.Div([
                        html.Div("JO 291", style=futuristic_styles["metric_small"], className="mb-2"),
                        html.Div([
                            html.Div(style={"width": "70%", "height": "100%", "background": "linear-gradient(90deg, #00d4ff, #58a6ff)", "borderRadius": "4px"})
                        ], className="progress-bar mb-2"),
                        html.Div("C1 21: DISK DRIVE DISK 1 TO MC", style=futuristic_styles["metric_small"])
                    ], className="mt-3")
                ], style=futuristic_styles["monitor_panel"])
            ], md=3),
            
            # Center Panel - Biological Data
            dbc.Col([
                html.Div([
                    # ECG and SpO2 displays
                    html.Div([
                        html.Div([
                            html.H6("ECG", style={"color": "#ffffff", "textAlign": "center"}),
                            dcc.Graph(id="ecg-graph", config={"displayModeBar": False}, style={"height": "100px"})
                        ], className="col-6"),
                        html.Div([
                            html.H6("SpO2", style={"color": "#ffffff", "textAlign": "center"}),
                            html.Div(id="spo2-value", style=futuristic_styles["metric_large"], className="text-center"),
                            html.Div("PLS 98", style=futuristic_styles["metric_small"], className="text-center")
                        ], className="col-6")
                    ], className="row mb-4"),
                    
                    # Heart rate and blood pressure
                    html.Div([
                        html.Div([
                            html.H6("HEART RATE", style={"color": "#ffffff", "textAlign": "center"}),
                            html.Div(id="hr-value", style=futuristic_styles["metric_large"], className="text-center"),
                            dcc.Graph(id="hr-graph", config={"displayModeBar": False}, style={"height": "120px"})
                        ], className="col-6"),
                        html.Div([
                            html.H6("BLOOD PRESSURE", style={"color": "#ffffff", "textAlign": "center"}),
                            html.Div(id="bp-value", style=futuristic_styles["metric_large"], className="text-center"),
                            dcc.Graph(id="bp-graph", config={"displayModeBar": False}, style={"height": "120px"})
                        ], className="col-6")
                    ], className="row mb-4"),
                    
                    # Environmental data
                    html.Div([
                        html.Div([
                            html.H6("O2 CONSUMPTION", style={"color": "#ffffff", "textAlign": "center"}),
                            html.Div(id="o2-value", style=futuristic_styles["metric_medium"], className="text-center"),
                            dcc.Graph(id="o2-graph", config={"displayModeBar": False}, style={"height": "80px"})
                        ], className="col-4"),
                        html.Div([
                            html.H6("CO2 PRODUCTION", style={"color": "#ffffff", "textAlign": "center"}),
                            html.Div(id="co2-value", style=futuristic_styles["metric_medium"], className="text-center"),
                            dcc.Graph(id="co2-graph", config={"displayModeBar": False}, style={"height": "80px"})
                        ], className="col-4"),
                        html.Div([
                            html.H6("RADIATION", style={"color": "#ffffff", "textAlign": "center"}),
                            html.Div(id="radiation-value", style=futuristic_styles["metric_medium"], className="text-center"),
                            dcc.Graph(id="radiation-graph", config={"displayModeBar": False}, style={"height": "80px"})
                        ], className="col-4")
                    ], className="row")
                ], style=futuristic_styles["main_panel"])
            ], md=6),
            
            # Right Panel - System Status and Alerts
            dbc.Col([
                html.Div([
                    html.H6("SYSTEM STATUS", style={"color": "#00d4ff", "textAlign": "center", "marginBottom": "15px"}),
                    html.Div(id="mission-status", style={"textAlign": "center", "marginBottom": "20px"}),
                    
                    # VO2max display
                    html.Div([
                        html.H6("AEROBIC CAPACITY", style={"color": "#ffffff", "textAlign": "center"}),
                        html.Div(id="vo2max-value", style=futuristic_styles["metric_large"], className="text-center"),
                        dcc.Graph(id="vo2max-graph", config={"displayModeBar": False}, style={"height": "100px"})
                    ], className="mb-4"),
                    
                    # AstroMed AI Parameters
                    html.Div([
                        html.H6("ASTROMED AI PARAMETERS", style={"color": "#00d4ff", "textAlign": "center", "marginBottom": "15px"}),
                        
                        # Water and Nutrition
                        dbc.Row([
                            dbc.Col([
                                html.Div([
                                    html.Small("WATER INTAKE", style={"color": "#8b949e"}),
                                    html.Div(id="water-value", style=futuristic_styles["metric_medium"], className="text-center")
                                ], className="text-center mb-2")
                            ], md=6),
                            dbc.Col([
                                html.Div([
                                    html.Small("NUTRITION", style={"color": "#8b949e"}),
                                    html.Div(id="nutrition-value", style=futuristic_styles["metric_medium"], className="text-center")
                                ], className="text-center mb-2")
                            ], md=6)
                        ], className="mb-3"),
                        
                        # Environmental
                        dbc.Row([
                            dbc.Col([
                                html.Div([
                                    html.Small("AIR QUALITY", style={"color": "#8b949e"}),
                                    html.Div(id="air-quality-value", style=futuristic_styles["metric_medium"], className="text-center")
                                ], className="text-center mb-2")
                            ], md=6),
                            dbc.Col([
                                html.Div([
                                    html.Small("TEMPERATURE", style={"color": "#8b949e"}),
                                    html.Div(id="temperature-value", style=futuristic_styles["metric_medium"], className="text-center")
                                ], className="text-center mb-2")
                            ], md=6)
                        ], className="mb-3"),
                        
                        # BMD Status
                        html.Div([
                            html.Small("BONE DENSITY STATUS", style={"color": "#8b949e"}),
                            html.Div(id="bmd-value", style=futuristic_styles["metric_medium"], className="text-center")
                        ], className="text-center mb-3")
                    ], className="mb-4"),
                    
                    # Alert system - Mejorado con toasts y acordeón
                    html.Div([
                        html.Div([
                            html.H6("ALERT SYSTEM", style={"color": "#00d4ff", "textAlign": "center", "marginBottom": "10px"}),
                            dbc.Badge(id="alert-count", children="0 Unread", color="danger", className="ms-2"),
                            dbc.Switch(
                                id="silence-alerts",
                                label="Silenciar (5 min)",
                                value=False,
                                className="ms-2",
                                style={"fontSize": "10px", "color": "#8b949e"}
                            )
                        ], className="d-flex justify-content-between align-items-center mb-3"),
                        
                        # Panel de acciones automáticas
                        html.Div([
                            html.H6("AUTO RESPONSE SYSTEM", style={"color": "#ff6b35", "textAlign": "center", "marginBottom": "10px"}),
                            html.Div(id="auto-actions-panel", style={
                                "backgroundColor": "#1a0a0a", 
                                "border": "1px solid #ff4444", 
                                "borderRadius": "5px", 
                                "padding": "10px",
                                "minHeight": "100px",
                                "maxHeight": "150px",
                                "overflowY": "auto"
                            })
                        ], className="mb-3"),
                        
                        # Acordeón compacto para alertas
                        dbc.Accordion([
                            dbc.AccordionItem([
                                html.Div(id="alert-list-compact", style={"maxHeight": "150px", "overflowY": "auto", "fontSize": "10px"})
                            ], title="Historial de Alertas", item_id="alert-accordion")
                        ], id="alert-accordion-container", flush=True, className="mb-3"),
                        
                        # Status banner compacto
                        html.Div(id="alert-banner-compact", className="text-center")
                    ])
                ], style=futuristic_styles["monitor_panel"])
            ], md=3)
        ], className="mb-3"),
        
        # Bottom Panel - Controls and Additional Data
        dbc.Row([
            dbc.Col([
                html.Div([
                    html.H6("MISSION CONTROL", style={"color": "#00d4ff", "textAlign": "center", "marginBottom": "15px"}),
                    dbc.Row([
                        dbc.Col([
                            dbc.Button("SIMULATE TACHYCARDIA", id="inject-tachy", color="warning", 
                                      className="mb-2 w-100", size="sm", style={"fontFamily": "'Courier New', monospace"}),
                            dbc.Button("SIMULATE HYPOXIA", id="inject-hypox", color="danger", 
                                      className="mb-2 w-100", size="sm", style={"fontFamily": "'Courier New', monospace"}),
                            dbc.Button("SIMULATE FIEBRE", id="inject-fever", color="warning", 
                                      className="mb-2 w-100", size="sm", style={"fontFamily": "'Courier New', monospace"})
                        ], md=4),
                        dbc.Col([
                            dbc.Button("SIMULATE RADIATION SPIKE", id="inject-radiation", color="dark", 
                                      className="mb-2 w-100", size="sm", style={"fontFamily": "'Courier New', monospace"}),
                            dbc.Button("SIMULATE VO2 DECLINE", id="inject-vo2", color="info", 
                                      className="mb-2 w-100", size="sm", style={"fontFamily": "'Courier New', monospace"}),
                            dbc.Button("SIMULATE ESTRÉS", id="inject-stress", color="danger", 
                                      className="mb-2 w-100", size="sm", style={"fontFamily": "'Courier New', monospace"})
                        ], md=4),
                        dbc.Col([
                            dbc.Button("SIMULATE HYPERTENSIÓN", id="inject-hypertension", color="danger", 
                                      className="mb-2 w-100", size="sm", style={"fontFamily": "'Courier New', monospace"}),
                            dbc.Button("SIMULATE FALLA AIRE", id="inject-air-failure", color="dark", 
                                      className="mb-2 w-100", size="sm", style={"fontFamily": "'Courier New', monospace"}),
                            dbc.Button("RESET SIMULATION", id="reset-simulation", color="secondary", 
                                      className="mb-2 w-100", size="sm", style={"fontFamily": "'Courier New', monospace"})
                        ], md=4)
                    ]),
                    html.Div(id="last-sample", style={"marginTop": "15px", "fontSize": "11px", "color": "#8b949e", "textAlign": "center"})
                ], style=futuristic_styles["data_display"])
            ], width=12)
        ]),
        
        # Hidden components
        dcc.Interval(id="interval-component", interval=SAMPLE_INTERVAL_MS, n_intervals=0),
        dcc.Interval(id="alert-interval", interval=5000, n_intervals=0),  # Para updates de alertas cada 5s
        dcc.Store(id="data-store"),
        dcc.Store(id="alert-store", data={"unread_count": 0, "silenced_until": None}),

        # Toast para alertas flotantes
        dbc.Toast(
            id="alert-toast",
            header="🚨 NASA MISSION CONTROL ALERT",
            children="",
            is_open=False,
            dismissable=True,
            duration=4000,
            icon="danger",
            style={
                "position": "fixed",
                "top": "20px",
                "right": "20px",
                "zIndex": 9999,
                "minWidth": "350px",
                "backgroundColor": "#1a1a2e",
                "border": "2px solid #ff4444",
                "borderRadius": "8px",
                "boxShadow": "0px 0px 20px rgba(255, 68, 68, 0.5)",
                "color": "white",
                "fontFamily": "'Courier New', monospace"
            }
        ),

        # Modal para alertas críticas
        dbc.Modal([
            dbc.ModalHeader([
                html.Span("🚨", className="me-2"),
                "CRITICAL ALERT - NASA MISSION CONTROL"
            ], style={"backgroundColor": "#2d0000", "color": "#ff4444", "fontFamily": "'Courier New', monospace"}),
            dbc.ModalBody([
                html.Div(id="modal-alert-content", style={"fontFamily": "'Courier New', monospace"}),
                html.Hr(style={"borderColor": "#ff4444"}),
                html.Small("TIMESTAMP: ", style={"color": "#aaaaaa"}),
                html.Span(id="modal-timestamp", style={"color": "#00d4ff"})
            ], style={"backgroundColor": "#0d1117", "color": "white"}),
            dbc.ModalFooter([
                dbc.Button("View Log", id="view-log-btn", color="info", size="sm", className="me-2"),
                dbc.Button("Acknowledge", id="acknowledge-btn", color="danger", size="sm")
            ], style={"backgroundColor": "#161b22", "borderTop": "1px solid #30363d"})
        ], id="critical-alert-modal", is_open=False, size="lg", backdrop="static", keyboard=False)
    ],
    fluid=True,
    style={"backgroundColor": "#0d1117", "minHeight": "100vh", "padding": "15px"}
)

# -----------------------
# Callbacks
# -----------------------
@app.callback(
    Output("data-store", "data"),
    Output("main-waveform", "figure"),
    Output("hr-graph", "figure"),
    Output("bp-graph", "figure"),
    Output("vo2max-graph", "figure"),
    Output("o2-graph", "figure"),
    Output("co2-graph", "figure"),
    Output("radiation-graph", "figure"),
    Output("ecg-graph", "figure"),
    Output("hr-value", "children"),
    Output("spo2-value", "children"),
    Output("bp-value", "children"),
    Output("vo2max-value", "children"),
    Output("o2-value", "children"),
    Output("co2-value", "children"),
    Output("radiation-value", "children"),
    Output("water-value", "children"),
    Output("nutrition-value", "children"),
    Output("air-quality-value", "children"),
    Output("temperature-value", "children"),
    Output("bmd-value", "children"),
    Output("mission-status", "children"),
    Output("current-time", "children"),
    Output("last-sample", "children"),
    Input("interval-component", "n_intervals"),
    Input("inject-tachy", "n_clicks"),
    Input("inject-hypox", "n_clicks"),
    Input("inject-radiation", "n_clicks"),
    Input("inject-vo2", "n_clicks"),
    State("data-store", "data"),
    prevent_initial_call=False,
)
def update_data(n_intervals, inject_tachy, inject_hypox, inject_radiation, inject_vo2, stored):
    global df
    ctx = dash.callback_context
    triggered = ctx.triggered[0]["prop_id"] if ctx.triggered else None

    # Validar que el DataFrame no esté vacío
    if df.empty:
        df = initialize_dataframe()
    
    prev = df.iloc[-1].to_dict() if not df.empty else None
    sample = simulate_vitals(prev)

    # Inyección de anomalías específicas
    if triggered and "inject-tachy" in triggered:
        sample["hr"] += 50
    if triggered and "inject-hypox" in triggered:
        sample["spo2"] -= 15
    if triggered and "inject-radiation" in triggered:
        sample["radiation"] += 30  # Pico de radiación SPE
    if triggered and "inject-vo2" in triggered:
        sample["vo2max"] -= 5  # Pérdida de capacidad aeróbica

    df = pd.concat([df, pd.DataFrame([sample])], ignore_index=True)
    if len(df) > BUFFER_SIZE:
        df = df.iloc[-BUFFER_SIZE:].reset_index(drop=True)

    # Función helper para crear gráficos NASA style
    def create_nasa_graph(x_data, y_data, color="#00d4ff", height=150):
        try:
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=x_data, y=y_data, mode="lines", 
                                    line=dict(color=color, width=2)))
            fig.update_layout(
                margin=dict(l=20, r=20, t=20, b=20), 
                height=height, 
                template="plotly_dark",
                showlegend=False,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                xaxis=dict(showgrid=False, showticklabels=False),
                yaxis=dict(showgrid=True, gridcolor='rgba(0,212,255,0.1)')
            )
            return fig
        except Exception as e:
            print(f"Error creando gráfico: {e}")
            # Retornar gráfico vacío en caso de error
            fig = go.Figure()
            fig.update_layout(
                margin=dict(l=20, r=20, t=20, b=20), 
                height=height, 
                template="plotly_dark",
                showlegend=False,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)'
            )
            return fig

    # Crear waveform principal (combinación de múltiples señales)
    try:
        main_waveform = go.Figure()
        main_waveform.add_trace(go.Scatter(x=df["timestamp"], y=df["hr"]/10, mode="lines", 
                                          line=dict(color="#00d4ff", width=2), name="HR"))
        main_waveform.add_trace(go.Scatter(x=df["timestamp"], y=df["spo2"]/2, mode="lines", 
                                          line=dict(color="#58a6ff", width=1), name="SpO2"))
        main_waveform.add_trace(go.Scatter(x=df["timestamp"], y=df["ecg"]*5, mode="lines", 
                                          line=dict(color="#f0f6fc", width=1), name="ECG"))
        main_waveform.update_layout(
            margin=dict(l=10, r=10, t=10, b=10), 
            height=80, 
            template="plotly_dark",
            showlegend=False,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            xaxis=dict(showgrid=False, showticklabels=False),
            yaxis=dict(showgrid=True, gridcolor='rgba(0,212,255,0.1)', showticklabels=False)
        )
    except Exception as e:
        print(f"Error creando waveform principal: {e}")
        main_waveform = go.Figure()
        main_waveform.update_layout(
            margin=dict(l=10, r=10, t=10, b=10), 
            height=80, 
            template="plotly_dark",
            showlegend=False,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)'
        )

    # Crear todos los gráficos
    fig_hr = create_nasa_graph(df["timestamp"], df["hr"], "#ff6b6b", 120)
    fig_bp = create_nasa_graph(df["timestamp"], df["bp_systolic"], "#45b7d1", 120)
    fig_vo2max = create_nasa_graph(df["timestamp"], df["vo2max"], "#96ceb4", 100)
    fig_o2 = create_nasa_graph(df["timestamp"], df["o2_consumption"], "#feca57", 80)
    fig_co2 = create_nasa_graph(df["timestamp"], df["co2_production"], "#ff9ff3", 80)
    fig_radiation = create_nasa_graph(df["timestamp"], df["radiation"], "#ff3838", 80)
    
    # ECG con estilo especial
    ecg_fig = create_nasa_graph(df["timestamp"], df["ecg"], "#ffd93d", 100)

    # Valores numéricos actuales
    hr_value = f"{sample['hr']:.0f} BPM"
    spo2_value = f"{sample['spo2']:.1f}%"
    bp_value = f"{sample['bp_systolic']:.0f}/{sample['bp_diastolic']:.0f}"
    vo2max_value = f"{sample['vo2max']:.1f}"
    o2_value = f"{sample['o2_consumption']:.2f} kg/d"
    co2_value = f"{sample['co2_production']:.2f} kg/d"
    radiation_value = f"{sample['radiation']:.2f} mSv"
    
    # Nuevos valores AstroMed AI
    water_value = f"{sample['water_potable']:.1f}L"
    nutrition_value = f"{sample['food_calories']:.0f} kcal"
    air_quality_value = f"O2: {sample['air_o2']:.1f}%"
    temperature_value = f"{sample['temperature']:.1f}°C"
    bmd_value = f"Hip: {sample['bmd_hip']:.1f}%"

    # Estado de la misión
    mission_status = "🟢 MISSION NOMINAL" if all([
        HR_ALERT_LOW <= sample['hr'] <= HR_ALERT_HIGH,
        sample['spo2'] >= SPO2_ALERT_LOW,
        sample['radiation'] <= RADIATION_ALERT_DAILY
    ]) else "🟡 MISSION WARNING" if any([
        sample['hr'] > HR_ALERT_HIGH or sample['hr'] < HR_ALERT_LOW,
        sample['spo2'] < SPO2_ALERT_LOW,
        sample['radiation'] > RADIATION_ALERT_DAILY
    ]) else "🔴 MISSION CRITICAL"

    # Timestamp actual
    current_time = sample['timestamp'].strftime('%H:%M:%S')
    
    # Información del último sample
    last_sample_text = f"LAST UPDATE: {sample['timestamp'].strftime('%H:%M:%S')} UTC | HR: {sample['hr']:.0f} | SpO2: {sample['spo2']:.1f}% | BP: {sample['bp_systolic']:.0f}/{sample['bp_diastolic']:.0f}"
    
    store_payload = df.to_dict(orient="records")
    return (store_payload, main_waveform, fig_hr, fig_bp, fig_vo2max, 
            fig_o2, fig_co2, fig_radiation, ecg_fig, hr_value, spo2_value, 
            bp_value, vo2max_value, o2_value, co2_value, radiation_value,
            water_value, nutrition_value, air_quality_value, temperature_value, bmd_value,
            mission_status, current_time, last_sample_text)

@app.callback(
    Output("alert-banner-compact", "children"),
    Output("alert-list-compact", "children"),
    Output("alert-count", "children"),
    Output("auto-actions-panel", "children"),
    Output("alert-toast", "is_open"),
    Output("alert-toast", "children"),
    Output("alert-toast", "icon"),
    Output("alert-toast", "header"),
    Output("critical-alert-modal", "is_open"),
    Output("modal-alert-content", "children"),
    Output("modal-timestamp", "children"),
    Output("alert-store", "data"),
    Input("data-store", "data"),
    Input("alert-interval", "n_intervals"),
    Input("silence-alerts", "value"),
    State("alert-store", "data"),
)
def analyze_and_show(data_records, alert_n_intervals, silence_alerts, alert_store):
    global alerts, df
    if data_records is None or len(data_records) == 0:
        return "", "", "0 Unread", "", False, "", "info", "", False, "", "", alert_store

    try:
        local_df = pd.DataFrame(data_records)
        if local_df.empty:
            return "", "", "0 Unread", "", False, "", "info", "", False, "", "", alert_store
        detection = detect_anomaly(local_df)
    except Exception as e:
        print(f"Error en analyze_and_show: {e}")
        return "", "", "0 Unread", "", False, "", "info", "", False, "", "", alert_store

    # Verificar si las alertas están silenciadas
    current_time = datetime.datetime.now()
    silenced_until = alert_store.get("silenced_until")
    is_silenced = silence_alerts or (silenced_until and current_time < datetime.datetime.fromisoformat(silenced_until))
    
    # Inicializar contadores
    unread_count = alert_store.get("unread_count", 0)
    toast_open = False
    toast_children = ""
    toast_icon = "info"
    toast_header = "🚨 NASA MISSION CONTROL ALERT"
    modal_open = False
    modal_content = ""
    modal_timestamp = ""
    
    # Panel de acciones automáticas
    auto_actions_panel = html.Div([
        html.Div("🤖 Sistema de respuesta automática inactivo", 
                style={"color": "#8b949e", "textAlign": "center", "fontSize": "12px"})
    ])

    # Verificar si hay cualquier anomalía (incluyendo nuevos parámetros AstroMed AI)
    has_anomaly = any([
        detection["hr_anomaly"], detection["spo2_anomaly"], detection["bp_anomaly"],
        detection["o2_anomaly"], detection["co2_anomaly"], detection["radiation_anomaly"],
        detection["vo2max_anomaly"], detection["water_anomaly"], detection["food_anomaly"],
        detection["urine_anomaly"], detection["bmd_anomaly"], detection["air_anomaly"],
        detection["temp_anomaly"], detection["water_quality_anomaly"]
    ])
    
    # Banner compacto por defecto
    banner = html.Div([
        html.H6("🟢 SYSTEM STATUS: NOMINAL", style=futuristic_styles["status_normal"])
    ])
    
    if has_anomaly and not is_silenced:
        reason = "; ".join(detection["reason"])
        latest_data = local_df.iloc[-1]
        alert_info = {
            "reason": reason,
            "alert_types": detection["alert_types"],
            "latest": {
                "hr": float(latest_data["hr"]), 
                "spo2": float(latest_data["spo2"]),
                "bp_systolic": float(latest_data["bp_systolic"]),
                "bp_diastolic": float(latest_data["bp_diastolic"]),
                "o2_consumption": float(latest_data["o2_consumption"]),
                "radiation": float(latest_data["radiation"]),
                "vo2max": float(latest_data["vo2max"])
            },
        }
        intervene(alert_info)
        unread_count += 1

        # Manejar acciones automáticas
        if detection["auto_actions"]:
            auto_actions_panel = html.Div([
                html.Div([
                    html.Span("🚨", className="me-2"),
                    html.Span(f"RESPUESTA AUTOMÁTICA - {detection['priority_level'].upper()}", 
                            style={"color": "#ff4444", "fontWeight": "bold", "fontSize": "12px"})
                ], className="mb-2"),
                html.Div([
                    html.Div(action, style={
                        "color": "#ff6b35", 
                        "fontSize": "10px", 
                        "marginBottom": "3px",
                        "padding": "2px 5px",
                        "backgroundColor": "#2d1b0b",
                        "borderRadius": "3px",
                        "borderLeft": "2px solid #ff6b35"
                    }) for action in detection["auto_actions"]
                ])
            ])

        # Determinar nivel de alerta basado en severidad
        has_critical = any(alert["severity"] == "critical" for alert in detection["alert_types"])
        has_high = any(alert["severity"] == "high" for alert in detection["alert_types"])
        
        # Configurar toast
        if has_critical:
            toast_open = True
            toast_icon = "danger"
            toast_header = "🚨 CRITICAL ALERT"
            toast_children = f"CRITICAL: {reason[:100]}..."
            modal_open = True
            modal_content = html.Div([
                html.H5("CRITICAL CONDITION DETECTED", style={"color": "#ff5555", "marginBottom": "15px"}),
                html.P(reason, style={"marginBottom": "10px"}),
                html.Div([
                    html.Small(f"Latest Values: HR: {latest_data['hr']:.0f}, SpO2: {latest_data['spo2']:.1f}%, BP: {latest_data['bp_systolic']:.0f}/{latest_data['bp_diastolic']:.0f}")
                ], style={"backgroundColor": "#1a1a2e", "padding": "10px", "borderRadius": "5px"})
            ])
            modal_timestamp = current_time.strftime('%Y-%m-%d %H:%M:%S') + " UTC"
            banner = html.Div([
                html.H6("🔴 SYSTEM STATUS: CRITICAL", style=futuristic_styles["status_critical"])
            ])
        elif has_high:
            toast_open = True
            toast_icon = "warning"
            toast_header = "⚠️ WARNING ALERT"
            toast_children = f"WARNING: {reason[:100]}..."
            banner = html.Div([
                html.H6("🟡 SYSTEM STATUS: WARNING", style=futuristic_styles["status_warning"])
            ])
        else:
            toast_open = True
            toast_icon = "info"
            toast_header = "ℹ️ CAUTION ALERT"
            toast_children = f"CAUTION: {reason[:100]}..."
            banner = html.Div([
                html.H6("🟠 SYSTEM STATUS: CAUTION", style={"color": "#ff8800", "fontSize": "14px", "fontWeight": "bold"})
            ])

    # Historial de alertas compacto
    alert_items = []
    for i, a in enumerate(alerts[:5]):  # Solo mostrar las últimas 5 en versión compacta
        timestamp = a["timestamp"].split('T')[1][:8] if 'T' in a["timestamp"] else a["timestamp"][:8]
        
        # Determinar el color basado en el tipo de alerta si está disponible
        alert_style = {"color": "#cccccc", "border": "#333"}
        if "alert_types" in a and a["alert_types"]:
            first_alert = a["alert_types"][0]
            style = get_alert_style(first_alert["type"], first_alert["subtype"])
            alert_style = {
                "color": style["color"],
                "border": style["border"],
                "backgroundColor": f"{style['bg']}40"
            }
        
        alert_items.append(
            html.Div([
                html.Small(f"[{timestamp}]", style={"color": "#00d4ff", "fontWeight": "bold", "fontSize": "9px"}),
                html.Div(a["reason"][:80] + "..." if len(a["reason"]) > 80 else a["reason"], style={
                    "fontSize": "9px", 
                    "marginTop": "2px", 
                    "color": alert_style["color"],
                    "padding": "3px",
                    "borderLeft": f"2px solid {alert_style['border']}",
                    "backgroundColor": alert_style.get("backgroundColor", "transparent"),
                    "borderRadius": "2px"
                })
            ], style={"marginBottom": "3px"})
        )

    # Actualizar alert store
    if silence_alerts:
        silenced_until = (current_time + datetime.timedelta(minutes=5)).isoformat()
        alert_store["silenced_until"] = silenced_until
    
    alert_store["unread_count"] = unread_count

    return (banner, alert_items, f"{unread_count} Unread", auto_actions_panel, toast_open, toast_children, 
            toast_icon, toast_header, modal_open, modal_content, modal_timestamp, alert_store)

# Callback para manejar el modal de alertas críticas
@app.callback(
    Output("critical-alert-modal", "is_open", allow_duplicate=True),
    Output("alert-store", "data", allow_duplicate=True),
    Input("acknowledge-btn", "n_clicks"),
    Input("view-log-btn", "n_clicks"),
    State("alert-store", "data"),
    prevent_initial_call=True
)
def handle_modal_actions(ack_clicks, view_clicks, alert_store):
    ctx = dash.callback_context
    if not ctx.triggered:
        return False, alert_store
    
    triggered_id = ctx.triggered[0]["prop_id"].split(".")[0]
    
    if triggered_id == "acknowledge-btn":
        # Marcar alertas como leídas
        alert_store["unread_count"] = 0
        return False, alert_store
    elif triggered_id == "view-log-btn":
        # Mantener modal abierto pero actualizar datos
        return True, alert_store
    
    return False, alert_store

# Callback para simular triggers de alertas (ejemplo)
@app.callback(
    Output("alert-interval", "interval", allow_duplicate=True),
    Input("inject-tachy", "n_clicks"),
    Input("inject-hypox", "n_clicks"),
    Input("inject-radiation", "n_clicks"),
    Input("inject-vo2", "n_clicks"),
    Input("inject-fever", "n_clicks"),
    Input("inject-stress", "n_clicks"),
    Input("inject-hypertension", "n_clicks"),
    Input("inject-air-failure", "n_clicks"),
    Input("reset-simulation", "n_clicks"),
    prevent_initial_call=True
)
def trigger_alert_simulation(tachy_clicks, hypox_clicks, rad_clicks, vo2_clicks, 
                           fever_clicks, stress_clicks, hypertension_clicks, 
                           air_failure_clicks, reset_clicks):
    """Simula triggers de alertas basados en botones de inyección"""
    ctx = dash.callback_context
    if not ctx.triggered:
        return 5000  # Intervalo normal de 5 segundos
    
    triggered_id = ctx.triggered[0]["prop_id"].split(".")[0]
    
    if triggered_id == "reset-simulation":
        return 5000  # Volver al intervalo normal
    
    # Reducir intervalo temporalmente para mostrar alertas más rápido
    return 1000  # 1 segundo para mostrar alertas inmediatamente

# -----------------------
# Ejecutar app
# -----------------------
if __name__ == "__main__":
    app.run(debug=True)
