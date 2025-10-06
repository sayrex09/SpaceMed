# Parámetros del Sistema AstroMed AI - NASA Standards

## Configuración General

| Parámetro | Valor | Descripción |
|-----------|-------|-------------|
| `SAMPLE_INTERVAL_MS` | 1000 ms | Intervalo de muestreo de datos (1 segundo) |
| `BUFFER_SIZE` | 120 | Tamaño del buffer de datos históricos |
| `ANOMALY_ZSCORE` | 2.5 | Umbral de Z-score para detección de anomalías |

---

## Signos Vitales

### Ritmo Cardíaco (Heart Rate)

| Parámetro | Valor | Unidad | Descripción |
|-----------|-------|--------|-------------|
| `HR_REST_LOW` | 60 | BPM | Límite inferior en reposo |
| `HR_REST_HIGH` | 100 | BPM | Límite superior en reposo |
| `HR_EXERCISE_HIGH` | 180 | BPM | Límite máximo durante ejercicio |
| `HR_ALERT_LOW` | 50 | BPM | Alerta de bradicardia |
| `HR_ALERT_HIGH` | 180 | BPM | Alerta de taquicardia |

### Presión Arterial (Blood Pressure)

| Parámetro | Valor | Unidad | Descripción |
|-----------|-------|--------|-------------|
| `BP_SYSTOLIC_NORMAL` | 120 | mmHg | Presión sistólica normal |
| `BP_DIASTOLIC_NORMAL` | 80 | mmHg | Presión diastólica normal |
| `BP_SYSTOLIC_LOW` | 90 | mmHg | Límite inferior sistólica |
| `BP_SYSTOLIC_HIGH` | 140 | mmHg | Límite superior sistólica |
| `BP_DIASTOLIC_LOW` | 60 | mmHg | Límite inferior diastólica |
| `BP_DIASTOLIC_HIGH` | 90 | mmHg | Límite superior diastólica |

### Oxigenación (SpO2)

| Parámetro | Valor | Unidad | Descripción |
|-----------|-------|--------|-------------|
| `SPO2_NORMAL_LOW` | 95 | % | Límite inferior normal |
| `SPO2_NORMAL_HIGH` | 100 | % | Límite superior normal |
| `SPO2_ALERT_LOW` | 92 | % | Alerta por hipoxia |

---

## Parámetros Metabólicos

### Consumo de O2

| Parámetro | Valor | Unidad | Descripción |
|-----------|-------|--------|-------------|
| `O2_CONSUMPTION_NOMINAL` | 0.89 | kg/día | Consumo nominal para astronauta de 82kg |
| `O2_CONSUMPTION_LOW` | 0.61 | kg/día | Límite inferior |
| `O2_CONSUMPTION_HIGH` | 1.08 | kg/día | Límite superior |
| `O2_CONSUMPTION_ALERT_HIGH` | 1.2 | kg/día | Alerta de sobre-esfuerzo |

### Producción de CO2

| Parámetro | Valor | Unidad | Descripción |
|-----------|-------|--------|-------------|
| `CO2_PRODUCTION_NOMINAL` | 1.08 | kg/día | Producción nominal |
| `CO2_PRODUCTION_LOW` | 0.74 | kg/día | Límite inferior |
| `CO2_PRODUCTION_HIGH` | 1.31 | kg/día | Límite superior |
| `CO2_ENVIRONMENTAL_ALERT` | 0.5 | % ppCO2 | Alerta ambiental |

---

## Radiación

| Parámetro | Valor | Unidad | Descripción |
|-----------|-------|--------|-------------|
| `RADIATION_NOMINAL_DAILY` | 0.5 | mSv | Exposición diaria nominal en Marte |
| `RADIATION_MONTHLY_LIMIT` | 250 | mSv | Límite mensual (30 días) |
| `RADIATION_ALERT_DAILY` | 50 | mSv/mes | Alerta diaria |
| `RADIATION_SPE_ALERT` | 100 | mSv | Alerta de pico SPE (Solar Particle Event) |

---

## Capacidad Aeróbica (VO2max)

| Parámetro | Valor | Unidad | Descripción |
|-----------|-------|--------|-------------|
| `VO2MAX_NORMAL` | 32.9 | ml/min/kg | VO2max en microgravedad |
| `VO2MAX_SURFACE` | 36.5 | ml/min/kg | VO2max en superficie |
| `VO2MAX_DECREMENT_THRESHOLD` | 0.20 | ratio | 20% de decremento permitido |
| `VO2MAX_ALERT_LOW` | 30 | ml/min/kg | Riesgo para EVA |

---

## Hidratación y Agua

### Consumo de Agua

| Parámetro | Valor | Unidad | Descripción |
|-----------|-------|--------|-------------|
| `WATER_TOTAL_NOMINAL` | 4.53 | kg/día | Consumo total nominal |
| `WATER_POTABLE_NOMINAL` | 2.79 | kg/día | Agua potable nominal |
| `WATER_TOTAL_LOW` | 3.37 | kg/día | Límite inferior total |
| `WATER_TOTAL_HIGH` | 5.69 | kg/día | Límite superior total |
| `WATER_POTABLE_MIN` | 2.5 | L | Mínimo potable |
| `WATER_ALERT_LOW` | 2.5 | L | Alerta de deshidratación |

### Calidad del Agua

| Parámetro | Valor | Descripción |
|-----------|-------|-------------|
| `WATER_QUALITY_SAFE` | True | Cumple con SWEGs (Spacecraft Water Exposure Guidelines) |
| `WATER_CONTAMINANT_LIMIT` | 0 | Límite de contaminantes |

---

## Nutrición

### Comida (Sólidos/Calorías)

| Parámetro | Valor | Unidad | Descripción |
|-----------|-------|--------|-------------|
| `FOOD_SOLIDS_NOMINAL` | 0.80 | kg/día | Sólidos nominales |
| `FOOD_CALORIES_LOW` | 2000 | kcal/día | Límite inferior calórico |
| `FOOD_CALORIES_HIGH` | 3000 | kcal/día | Límite superior calórico |
| `FOOD_SOLIDS_LOW` | 0.54 | kg/día | Límite inferior sólidos |
| `FOOD_SOLIDS_HIGH` | 0.96 | kg/día | Límite superior sólidos |
| `FOOD_CALORIES_ALERT_LOW` | 1800 | kcal/día | Alerta de fatiga |

---

## Función Renal

### Orina Output

| Parámetro | Valor | Unidad | Descripción |
|-----------|-------|--------|-------------|
| `URINE_NOMINAL` | 1.40 | kg/día | Producción nominal |
| `URINE_LOW` | 1.0 | kg/día | Límite inferior |
| `URINE_HIGH` | 2.0 | kg/día | Límite superior |
| `URINE_ALERT_LOW` | 1.0 | kg/día | Alerta de deshidratación |
| `URINE_ALERT_HIGH` | 2.5 | kg/día | Alerta de diuresis excesiva |

---

## Densidad Mineral Ósea (BMD)

| Parámetro | Valor | Unidad | Descripción |
|-----------|-------|--------|-------------|
| `BMD_TSCORE_MIN` | -1.0 | T-score | Mínimo pre-misión |
| `BMD_HIP_SPINE_MIN` | 95 | % | Mínimo durante misión (cadera/columna) |
| `BMD_LOSS_MAX_MONTHLY` | 2 | % | Pérdida máxima mensual |
| `BMD_LOSS_MAX_TOTAL` | 5 | % | Pérdida total máxima |
| `BMD_ALERT_MONTHLY` | 2 | % | Alerta pérdida mensual |
| `BMD_ALERT_TOTAL` | 5 | % | Alerta pérdida total |

---

## Calidad del Aire (ECLSS)

### Composición del Aire

| Parámetro | Valor | Unidad | Descripción |
|-----------|-------|--------|-------------|
| `AIR_O2_LOW` | 19.5 | % | Límite inferior de O2 |
| `AIR_O2_HIGH` | 23.1 | % | Límite superior de O2 |
| `AIR_CO2_MAX` | 0.5 | % | Máximo de CO2 permitido |
| `AIR_VENTILATION_LOW` | 0.076 | m/s | Ventilación mínima |
| `AIR_VENTILATION_HIGH` | 0.2 | m/s | Ventilación máxima |
| `AIR_CO2_ALERT` | 0.5 | % | Alerta de falla del scrubber |

---

## Temperatura y Humedad

| Parámetro | Valor | Unidad | Descripción |
|-----------|-------|--------|-------------|
| `TEMP_LOW` | 18 | °C | Temperatura mínima |
| `TEMP_HIGH` | 27 | °C | Temperatura máxima |
| `HUMIDITY_LOW` | 25 | % | Humedad mínima |
| `HUMIDITY_HIGH` | 75 | % | Humedad máxima |
| `TEMP_ALERT_LOW` | 15 | °C | Alerta de hipotermia |
| `TEMP_ALERT_HIGH` | 30 | °C | Alerta de estrés térmico |

---

## Valores de Simulación

### Valores Base (Iniciales)

| Parámetro | Valor | Descripción |
|-----------|-------|-------------|
| `hr_base` | 80 BPM | Ritmo cardíaco base |
| `spo2_base` | 97% | Saturación de oxígeno base |
| `bp_systolic_base` | 120 mmHg | Presión sistólica base |
| `bp_diastolic_base` | 80 mmHg | Presión diastólica base |

### Variabilidad Natural (Desviación Estándar)

| Parámetro | Valor | Descripción |
|-----------|-------|-------------|
| HR variability | ±2.0 BPM | Variabilidad del ritmo cardíaco |
| SpO2 variability | ±0.3% | Variabilidad de saturación |
| BP systolic variability | ±3.0 mmHg | Variabilidad presión sistólica |
| BP diastolic variability | ±2.0 mmHg | Variabilidad presión diastólica |
| O2 consumption variability | ±0.05 kg/día | Variabilidad consumo O2 |
| CO2 production variability | ±0.05 kg/día | Variabilidad producción CO2 |
| Radiation variability | ±0.02 mSv | Variabilidad radiación |
| VO2max variability | ±0.5 ml/min/kg | Variabilidad capacidad aeróbica |

### Rangos de Clipping (Valores Límite)

| Parámetro | Rango | Unidad | Descripción |
|-----------|-------|--------|-------------|
| HR | 30 - 200 | BPM | Rango de ritmo cardíaco |
| SpO2 | 85 - 100 | % | Rango de saturación |
| BP Systolic | 70 - 160 | mmHg | Rango presión sistólica |
| BP Diastolic | 40 - 100 | mmHg | Rango presión diastólica |
| O2 Consumption | 0.4 - 1.5 | kg/día | Rango consumo O2 |
| CO2 Production | 0.5 - 1.5 | kg/día | Rango producción CO2 |
| Radiation | ≥ 0 | mSv | Rango radiación |
| VO2max | 20 - 45 | ml/min/kg | Rango capacidad aeróbica |
| Water Total | 2.0 - 6.0 | kg/día | Rango agua total |
| Water Potable | 2.0 - 3.5 | kg/día | Rango agua potable |
| Food Solids | 0.3 - 1.2 | kg/día | Rango sólidos |
| Food Calories | 1500 - 3500 | kcal/día | Rango calorías |
| Urine Output | 0.5 - 3.0 | kg/día | Rango orina |
| BMD Hip/Spine | 90 - 100 | % | Rango densidad ósea |
| Air O2 | 18 - 25 | % | Rango O2 ambiental |
| Air CO2 | 0 - 1.0 | % | Rango CO2 ambiental |
| Air Ventilation | 0.05 - 0.25 | m/s | Rango ventilación |
| Temperature | 10 - 35 | °C | Rango temperatura |
| Humidity | 20 - 80 | % | Rango humedad |

---

## Anomalías Simuladas

### Probabilidad de Anomalías

| Parámetro | Valor | Descripción |
|-----------|-------|-------------|
| Probabilidad de anomalía | 1% | Probabilidad por ciclo de simulación |

### Tipos de Anomalías y Sus Efectos

| Tipo | Efecto | Descripción |
|------|--------|-------------|
| `tachy` | +30 a +50 BPM | Taquicardia por estrés |
| `brady` | -15 a -25 BPM | Bradicardia en microgravedad |
| `hypox` | -5 a -10% SpO2 | Hipoxia por CO2 alto |
| `hypotension` | -15 a -25 mmHg (sys), -8 a -15 mmHg (dia) | Hipotensión ortostática |
| `o2_overconsumption` | +0.1 a +0.3 kg/día | Sobre-esfuerzo |
| `radiation_spike` | +10 a +50 mSv | Pico de radiación SPE |
| `vo2_decline` | -2 a -5 ml/min/kg | Pérdida de capacidad aeróbica |
| `fever` | +2 a +4°C | Fiebre |
| `stress` | +20 a +40 BPM, -2 a -5% SpO2 | Estrés (múltiples síntomas) |
| `hypertension` | +20 a +40 mmHg (sys), +10 a +20 mmHg (dia) | Hipertensión |
| `air_failure` | -2 a -5% O2, +0.1 a +0.3% CO2 | Falla del sistema de aire |

---

## Sistema de Alertas

### Niveles de Severidad

| Nivel | Descripción |
|-------|-------------|
| `critical` | Condición crítica que requiere acción inmediata |
| `high` | Alerta alta que requiere atención urgente |
| `medium` | Advertencia que requiere monitoreo |
| `low` | Información de precaución |

### Tipos de Alertas

| Categoría | Subtipos |
|-----------|----------|
| `cardiac` | tachycardia, bradycardia, abnormal |
| `respiratory` | hypoxia, normal |
| `cardiovascular` | hypotension, hypertension |
| `metabolic` | o2_overconsumption, co2_elevated |
| `radiation` | spe_spike, elevated |
| `fitness` | vo2_decline |
| `hydration` | dehydration, overhydration |
| `nutrition` | deficit, overconsumption |
| `renal` | insufficiency, diuresis |
| `bone` | loss |
| `environmental` | air_quality, thermal_stress, hypothermia, water_contamination |
| `emergency` | auto_response |

---

## Sistema de Respuesta Automática

### Umbrales de Activación

| Condición | Umbral | Acción |
|-----------|--------|--------|
| Estrés cardiovascular + Hipoxia | HR > 100 AND SpO2 < 92 | Protocolo de emergencia crítico |
| Fiebre | Temperatura > 38°C | Administrar antipiréticos |
| Taquicardia | HR > 100 | Técnicas de relajación |
| Hipoxia | SpO2 < 92 | Oxígeno suplementario |
| Hipertensión | BP Systolic > 140 | Evaluar antihipertensivos |
| Hipotensión | BP Systolic < 90 | Fluidos intravenosos |
| Radiación elevada | Radiation > 50 mSv | Refugio en área blindada |
| Falla ambiental | Air O2 < 19.5% OR Air CO2 > 0.5% | Activar sistemas de respaldo ECLSS |
| Capacidad aeróbica crítica | VO2max < 30 | Cancelar EVA, intensificar ejercicio |

### Niveles de Prioridad

| Nivel | Descripción |
|-------|-------------|
| `critical` | Respuesta inmediata requerida |
| `high` | Respuesta urgente |
| `medium` | Respuesta necesaria |
| `normal` | Sin acción automática |

---

## Configuración de Interfaz

### Intervalos de Actualización

| Componente | Intervalo | Descripción |
|------------|-----------|-------------|
| `interval-component` | 1000 ms | Actualización de datos principales |
| `alert-interval` | 5000 ms | Actualización de alertas |

### Configuración de Alertas

| Parámetro | Valor | Descripción |
|-----------|-------|-------------|
| Duración del toast | 4000 ms | Tiempo de visualización de alertas flotantes |
| Tiempo de silencio | 5 minutos | Duración del silenciamiento de alertas |
| Alertas en historial compacto | 5 | Número de alertas mostradas en historial |

---

## Referencias NASA

Este sistema está basado en los siguientes estándares NASA:

- **NASA-STD-3001**: NASA Space Flight Human-System Standard
- **SWEGs**: Spacecraft Water Exposure Guidelines
- **ECLSS**: Environmental Control and Life Support System
- **EVA**: Extravehicular Activity
- **SPE**: Solar Particle Event
- **BMD**: Bone Mineral Density
- **VO2max**: Maximal Oxygen Uptake

---

## Notas Técnicas

1. **Microgravedad**: Los parámetros están ajustados para condiciones de microgravedad y superficie marciana.
2. **Astronauta de referencia**: Los valores están calculados para un astronauta de 82 kg.
3. **Detección estadística**: Se utiliza Z-score con umbral de 2.5 para detección de anomalías.
4. **Tiempo real**: El sistema opera con muestreo de 1 Hz (1 muestra por segundo).
5. **Buffer histórico**: Se mantienen 120 muestras (2 minutos) para análisis de tendencias.

---

**Documento generado automáticamente desde app.py**  
**Versión**: 1.0  
**Fecha**: 2025-10-05
