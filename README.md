# Minería de Datos Aplicada a la Gestión de Residuos Municipales en Chile (SINADER 2020–2024)

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=flat&logo=scikitlearn&logoColor=white)
![CRISP-DM](https://img.shields.io/badge/Metodolog%C3%ADa-CRISP--DM-2E7D32?style=flat)
![Datos Públicos](https://img.shields.io/badge/Datos-SINADER%20Chile-00695C?style=flat)

Pipeline completo de **ETL, Análisis Exploratorio y Clasificación Supervisada** bajo las metodologías **KDD y CRISP-DM** para predecir el destino final (**Valorización vs. Eliminación**) de las declaraciones anuales de residuos municipales no peligrosos en Chile registradas en el Sistema Nacional de Declaración de Residuos (**SINADER**, Ministerio del Medio Ambiente, 2020–2024).

---

## Problema y enfoque metodológico

1. **ETL y armonización (`merge_sinader.py` + notebook):** Consolidación de archivos multianuales 2020–2024, limpieza de volúmenes en toneladas, estandarización ortográfica regional y resolución de la inconsistencia de granularidad temporal en 2024, obteniendo un dataset limpio de **6.929 declaraciones anuales**.
2. **EDA multivariado:** Diagnóstico del desbalance de clases, distribución asimétrica de toneladas y valores atípicos, y diferencias territoriales por región y código LER.
3. **Modelamiento y optimización:** Comparación de **Árbol de Decisión** y **Regresión Logística** optimizados mediante `GridSearchCV` con validación cruzada estratificada de 5 pliegues, análisis de curvas ROC, matrices de confusión, importancia de variables y análisis crítico de errores.

---

## Resultados destacados

- **Mejor modelo:** Árbol de Decisión optimizado con **96.3% de Accuracy**, **AUC-ROC = 0.9791** y **F1-Score Macro = 0.9625** en prueba (brecha train–test de apenas `0.03%`, evidenciando excelente generalización y solo 31 errores de clasificación).
- **Variable dominante:** El tipo de residuo (**código LER**) explica el **89.72%** de la importancia predictiva en el árbol de decisión.
- **Interpretabilidad lineal:** La Regresión Logística evidencia que mayores volúmenes declarados en toneladas actúan como un factor fuertemente asociado a eliminación (coeficiente `-12.02`).

<p align="center">
  <img src="figuras/model_roc_curve.png" alt="Curva ROC de los modelos" width="48%" />
  <img src="figuras/model_dt_feature_importance.png" alt="Importancia de variables Árbol de Decisión" width="48%" />
</p>

---

## Estructura del repositorio

```text
mineria-datos-residuos-sinader/
├── Proyecto_Final_Residuos_final.ipynb          # Notebook principal ejecutado (ETL, EDA y ML)
├── merge_sinader.py                             # Script de consolidación de archivos SINADER
├── requirements.txt                             # Dependencias Python
├── data/
│   ├── generacion_municipal_residuos_consolidado.xlsx
│   └── diccionario_variables.md                 # Definición de variables
├── figuras/                                     # 11 gráficos de EDA y evaluación de modelos
└── informe/
    ├── informe_final_sinader.pdf                # Informe técnico académico (17 páginas)
    └── informe_final_sinader.tex                # Fuente LaTeX del informe
```

---

## Cómo ejecutar

```bash
pip install -r requirements.txt
jupyter notebook Proyecto_Final_Residuos_final.ipynb
```

---

## Autoría

- **Osvaldo González**, **Benjamín Sáez** y **César Sandoval**
- **Asignatura:** Minería de Datos (*Data Mining*) · Ingeniería en Estadística, Universidad Católica del Maule (UCM).
- **Docente:** Rodrigo Rivera.
