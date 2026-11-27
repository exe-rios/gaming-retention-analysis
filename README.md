# Gaming Retention & Churn Analysis (Python ETL + EDA)

Análisis estadístico y pipeline reproducible en **Python** sobre los hábitos de consumo, factores de **retención (continuidad)** y causas de **abandono (churn)** en videojuegos, a partir de una **encuesta real de 558 jugadores** recolectada en Esperanza, Santa Fe y alrededores (ITEC El Molino, 2025).

> **Foco del proyecto:** además del análisis exploratorio y las visualizaciones, este repositorio documenta un flujo real de **auditoría y depuración de datos (ETL)** que detecta y corrige errores estructurales de un dataset recolectado mediante Google Forms y consolidado en Excel.
>
> 📄 **Informe ejecutivo completo en PDF (reformado y verificado):** [docs/Informe_Analisis_Retencion_Videojuegos.pdf](docs/Informe_Analisis_Retencion_Videojuegos.pdf)

---

## 1. Hallazgos de Calidad de Datos (El valor del pipeline ETL)

Antes de graficar, `src/clean_data.py` audita los 558 registros originales (`data/raw/Encuestas_tp_2025.final.xlsx`) y detecta dos problemas reales de producción:

1. **Inconsistencias de mayúsculas/minúsculas (90 registros afectados):**
   - En `frecuencia` (45 registros) y `modo_juego` (45 registros) coexistían categorías duplicadas como `Diariamente` / `diariamente` o `Multiplayer` / `multiplayer`.
   - **Impacto directo:** sin normalizar, *"Varias veces a la semana"* (152) parecía liderar sobre *"Diariamente"* (144). Tras unificar el casing, **`Diariamente` pasa al 1.er lugar con 168 casos (30.1%)** frente a 161 (28.9%).
2. **Desfasaje exacto de columna en 170 registros (30.47% del dataset):**
   - Al consolidar respuestas provenientes de una variante del formulario que incluía una pregunta adicional sobre dedicación de tiempo, **exactamente 170 filas quedaron desplazadas una columna hacia la derecha**:
     - `motivo_continuidad` recibió respuestas temporales (*"No, dedico más tiempo a otras actividades"*, *"Sí, dedico más tiempo..."*, *"Depende del fin de semana"*).
     - `motivo_abandono` recibió en realidad las respuestas de **`motivo_continuidad`** (*Competitividad, Historia, Gráficos y estética, Jugar con amigos*, etc.).
   - **Resolución en código:** el script detecta automáticamente los 170 registros afectados, extrae la respuesta temporal a una nueva columna `dedicacion_tiempo`, **recupera el 100% de los 558 motivos de continuidad reales** y asigna `NaN` en `motivo_abandono` para esos 170 casos (quedando **n = 388 respuestas válidas y sin contaminación** para el análisis de churn).

![Auditoría de Calidad de Datos](outputs/charts/02_impacto_limpieza.png)

---

## 2. Principales Resultados del Análisis

### Perfil de consumo (n = 558)
- **Plataforma principal:** **PC lidera con 44.4%** (248 casos), seguida por **Consola con 31.2%** (174) y **Móvil con 23.7%** (132).
- **Modo preferido:** **64.7% prefiere Multiplayer** (361) frente a **35.3% Singleplayer** (197).
- **Frecuencia:** el **59.0% juega diariamente o varias veces por semana** (168 + 161 casos).

![Plataformas y Modo de Juego](outputs/charts/01_plataformas_y_modo.png)

### ¿Por qué continúan jugando? (n = 558 recuperados)
1. **Competitividad:** 163 casos (**29.2%**)
2. **Jugar con amigos:** 125 casos (**22.4%**)
3. **Historia:** 87 casos (**15.6%**)
4. **Gráficos y estética:** 85 casos (**15.2%**)
5. **Comunidad:** 40 casos (**7.2%**) · **Actualizaciones:** 36 (**6.5%**) · **Personalización:** 22 (**3.9%**)

> Más de la mitad de la retención (**51.6%**) se explica por el componente **competitivo y social**.

![Motivos de Continuidad](outputs/charts/03_motivos_continuidad.png)

### ¿Por qué abandonan un videojuego? (n = 388 respuestas válidas)
1. **Juego repetitivo y aburrido:** 122 casos (**31.4%**)
2. **Problemas técnicos (bug, lag):** 88 casos (**22.7%**)
3. **Cambio de intereses:** 80 casos (**20.6%**)
4. **Falta de actualización:** 45 casos (**11.6%**)
5. **Toxicidad en la comunidad:** 29 casos (**7.5%**)
6. **Dificultad excesiva:** 24 casos (**6.2%**)

> El **54.1% del churn** se concentra en dos factores accionables desde ingeniería y diseño de producto: **estancamiento/repetitividad** y **calidad técnica (bugs/lag)**.

![Motivos de Abandono](outputs/charts/04_motivos_abandono.png)

### Cruces por plataforma y rango etario
- **PC y Consola** muestran una retención fuertemente impulsada por **Competitividad** y **Jugar con amigos**, mientras que en **Móvil** cobran mayor peso relativo **Gráficos y estética** y el juego social casual.
- En el mapa de calor por edad, el abandono por **problemas técnicos** golpea especialmente fuerte en el tramo **16–20 años**, mientras que en **21–25 años** dominan el **juego repetitivo** y el **cambio de intereses**.

![Continuidad por Plataforma](outputs/charts/05_continuidad_por_plataforma.png)

![Abandono por Edad](outputs/charts/06_abandono_por_edad.png)

---

## 3. Estructura del Proyecto

```text
gaming-retention-analysis/
├── data/
│   ├── raw/
│   │   └── Encuestas_tp_2025.final.xlsx   # Dataset original anónimo (Google Forms -> Excel)
│   └── clean/
│       ├── encuestas_clean.csv            # Dataset depurado generado por el pipeline
│       └── quality_report.json            # Auditoría automática antes/después
├── src/
│   ├── clean_data.py                      # ETL: normalización, recuperación de 170 filas y auditoría
│   ├── generate_charts.py                 # Generación reproducible de los 6 gráficos (300 DPI)
│   └── run_pipeline.py                    # Punto de entrada único del pipeline
├── tests/
│   └── test_pipeline.py                   # Pruebas unitarias de integridad de datos
├── outputs/
│   ├── charts/                            # Gráficos exportados en PNG
│   └── summary_metrics.json               # Métricas consolidadas en JSON
└── requirements.txt
```

---

## 4. Cómo ejecutar el proyecto

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Ejecutar el pipeline completo (limpieza + auditoría + gráficos)
python -m src.run_pipeline

# 3. Correr pruebas automatizadas de integridad de datos
python -m unittest discover -s tests -v
```

---

## 5. Stack y Autoría

- **Tecnologías:** Python 3, Pandas, Matplotlib, Seaborn, OpenPyXL, Unittest.
- **Origen de datos:** Encuesta realizada en 2025 en la cátedra de Estadística — Tecnicatura Superior en Desarrollo de Software (**ITEC El Molino**, Esperanza, Santa Fe). Dataset 100% anónimo.
- **Autores del relevamiento original:** Exequiel Rios y Germán Domingues.
- **Refactorización del pipeline ETL, auditoría de calidad y visualización automatizada:** [Exequiel Rios](https://www.linkedin.com/in/exequiel-rios/) · [Portfolio](https://exe-rios.github.io/mi-porfolio/)
