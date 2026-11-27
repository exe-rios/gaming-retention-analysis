# Análisis de Retención y Abandono en Videojuegos (Python)

Este proyecto reúne los scripts de limpieza, verificación y análisis estadístico que armé en **Python** a partir de una encuesta real sobre hábitos de videojuegos respondida por **558 personas** de Esperanza, Santa Fe y alrededores (trabajo práctico de Estadística en ITEC El Molino, 2025).

Los datos se recolectaron con Google Forms y se exportaron a un Excel. Antes de sacar conclusiones, armé un proceso automático para depurar errores de carga que venían en la planilla original y dejar todos los gráficos reproducibles con un solo comando.

Si querés leer el informe completo ya pasado en limpio en PDF, lo podés abrir acá:
[docs/Informe_Analisis_Retencion_Videojuegos.pdf](docs/Informe_Analisis_Retencion_Videojuegos.pdf)

---

## 1. Qué problemas tenían los datos originales y cómo se resolvieron

Al revisar el Excel de origen (`data/raw/Encuestas_tp_2025.final.xlsx`) con `src/clean_data.py`, aparecieron dos problemas concretos:

1. **Diferencias de mayúsculas y minúsculas (90 respuestas):**
   En la columna de frecuencia había respuestas repetidas con distinta escritura (como `Diariamente` y `diariamente`, 45 casos) y lo mismo pasaba en el modo de juego (`Multiplayer` y `multiplayer`, otros 45 casos). Cuando se unifican, cambia incluso el resultado principal: sin limpiar parecía ganar "Varias veces a la semana" (152), pero al sumar las minúsculas **"Diariamente" pasa al primer lugar con 168 respuestas (30,1%)** frente a 161 (28,9%).

2. **170 filas con columnas corridas hacia la derecha (30,47% de la base):**
   Al juntar respuestas de dos versiones distintas del formulario (una tenía una pregunta extra sobre el tiempo dedicado a jugar), exactamente 170 filas quedaron desplazadas una columna. En esas filas, la columna de continuidad tenía respuestas de tiempo ("No, dedico más tiempo a otras actividades", "Depende del fin de semana") y la columna de abandono contenía en realidad los motivos de continuidad.
   El script detecta esas 170 filas, mueve la pregunta de tiempo a su propia columna (`dedicacion_tiempo`), **recupera los 558 motivos de continuidad reales** y deja vacío el campo de abandono en esos registros para no mezclar datos. Así quedan **388 respuestas válidas y limpias** para analizar por qué abandonan un juego.

![Comparación antes y después de limpiar los datos](outputs/charts/02_impacto_limpieza.png)

---

## 2. Resultados principales

### Cómo juegan (558 respuestas)
- **Plataforma elegida:** la **PC** lidera con el **44,4%** (248 personas), seguida por **Consola** con **31,2%** (174) y **Móvil** con **23,7%** (132).
- **Modo preferido:** el **64,7% elige Multiplayer** (361) y el **35,3% Singleplayer** (197).
- **Frecuencia:** casi 6 de cada 10 personas (59%) juegan todos los días o varias veces por semana.

![Plataformas y modo preferido](outputs/charts/01_plataformas_y_modo.png)

### Por qué siguen jugando (558 respuestas)
1. **Competitividad:** 163 (29,2%)
2. **Jugar con amigos:** 125 (22,4%)
3. **Historia:** 87 (15,6%)
4. **Gráficos y estética:** 85 (15,2%)
5. **Comunidad:** 40 (7,2%), **Actualizaciones:** 36 (6,5%) y **Personalización:** 22 (3,9%)

Más de la mitad de las respuestas (51,6%) se explica por el lado competitivo y social.

![Motivos para seguir jugando](outputs/charts/03_motivos_continuidad.png)

### Por qué abandonan un juego (388 respuestas válidas)
1. **Juego repetitivo y aburrido:** 122 (31,4%)
2. **Problemas técnicos (bug, lag):** 88 (22,7%)
3. **Cambio de intereses:** 80 (20,6%)
4. **Falta de actualización:** 45 (11,6%)
5. **Toxicidad en la comunidad:** 29 (7,5%)
6. **Dificultad excesiva:** 24 (6,2%)

El 54,1% de los abandonos pasa por dos puntos claros: que el juego se vuelva repetitivo o que tenga fallas técnicas.

![Motivos de abandono](outputs/charts/04_motivos_abandono.png)

### Diferencias según plataforma y edad
- En **Consola** pesa más la **competitividad** (37,4%), en **PC** se reparte parejo entre competitividad y jugar con amigos, y en **Móvil** sube mucho el peso de los gráficos y las actualizaciones.
- En el cruce por edad se nota que entre los **16 y 20 años** el motivo principal de abandono son los **problemas técnicos** (54 casos), mientras que entre los **21 y 25 años** pesan más el **juego repetitivo** (53) y el **cambio de intereses** (36).

![Motivos de continuidad por plataforma](outputs/charts/05_continuidad_por_plataforma.png)

![Motivos de abandono según rango de edad](outputs/charts/06_abandono_por_edad.png)

---

## 3. Estructura de archivos

```text
gaming-retention-analysis/
├── data/
│   ├── raw/Encuestas_tp_2025.final.xlsx          # Excel original de la encuesta (anónimo)
│   └── clean/
│       ├── encuestas_clean.csv                   # Datos ya limpios
│       └── quality_report.json                   # Resumen de los cambios aplicados
├── docs/
│   ├── informe_retencion_videojuegos.html        # Plantilla del informe
│   └── Informe_Analisis_Retencion_Videojuegos.pdf
├── src/
│   ├── clean_data.py                             # Limpieza y recuperación de filas corridas
│   ├── generate_charts.py                        # Generación de los 6 gráficos en PNG
│   └── run_pipeline.py                           # Ejecuta todo junto
├── tests/
│   └── test_pipeline.py                          # Pruebas unitarias de verificación
└── outputs/
    ├── charts/                                   # Gráficos en alta resolución
    └── summary_metrics.json                      # Totales en JSON
```

---

## 4. Cómo correrlo localmente

```bash
# Instalar librerías
pip install -r requirements.txt

# Ejecutar limpieza y volver a generar los gráficos
python -m src.run_pipeline

# Correr los tests de integridad
python -m unittest discover -s tests -v
```

---

## 5. Créditos

- **Herramientas usadas:** Python 3, Pandas, Matplotlib, Seaborn, OpenPyXL y Unittest.
- **Relevamiento original:** Exequiel Rios y Germán Domingues (Estadística, ITEC El Molino, 2025).
- **Contacto:** [LinkedIn](https://www.linkedin.com/in/exequiel-rios/) | [Portfolio](https://exe-rios.github.io/mi-porfolio/)
