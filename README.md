# Chatbot UPQ

Proyecto de la Tarea Especial 2. Es un chatbot que responde preguntas frecuentes sobre la Universidad Politécnica de Querétaro usando un modelo de aprendizaje supervisado.

La idea es sencilla: el usuario escribe una pregunta, el modelo detecta de qué tema es (reinscripción, transporte, credencial, etc.) y le contesta con la información oficial de ese tema. Si el modelo no está seguro de la respuesta, le dice que no entendió.

Todo corre en la computadora, sin usar APIs ni servicios en la nube.

**Integrantes:**
- Ordoñez Moreno Abraham
- Rico Ramirez Israel Esau
- Villafuerte Armenta Daniel Isaac


## Qué hay en el repositorio

- `corpus_upq.csv`: el dataset con las preguntas, la intención de cada una y su respuesta oficial (15 intenciones, 339 preguntas).
- `entrenamiento.ipynb`: el notebook donde se limpia el texto, se hace el TF-IDF, se entrenan y comparan SVM y KNN, y se guarda el modelo.
- `preprocesamiento.py`: la función que limpia el texto. La usan el notebook y la app.
- `modelo.pkl` y `vectorizador.pkl`: el modelo SVM y el TF-IDF ya entrenados.
- `respuestas.json`: las respuestas de cada intención y el umbral de confianza.
- `app.py`: la interfaz del chatbot hecha con Streamlit.
- `assets/`: las imágenes de perfil del chat.
- `.streamlit/config.toml`: el tema claro de la app.
- `requirements.txt`: las librerías que se necesitan.


## Cómo ejecutarlo

Se necesita tener Python instalado (versión 3.10 o más nueva).

### 1. Descargar el proyecto

Clonar el repositorio:

```
git clone https://github.com/USUARIO/chatbot-upq.git
cd chatbot-upq
```

O descargarlo en ZIP desde el botón verde **Code > Download ZIP** y descomprimirlo.

### 2. Crear el entorno virtual

Abrir una terminal dentro de la carpeta del proyecto y escribir:

```
python -m venv venv
```

Luego activarlo.

En Windows (PowerShell):

```
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
venv\Scripts\activate
```

En Mac o Linux:

```
source venv/bin/activate
```

Si se activó bien, aparece `(venv)` al inicio de la línea de la terminal.

### 3. Instalar las librerías

```
pip install -r requirements.txt
```

### 4. Entrenar el modelo

Este paso es opcional porque el repositorio ya trae el modelo entrenado (`modelo.pkl`, `vectorizador.pkl` y `respuestas.json`). Si se quiere volver a entrenar:

- Abrir `entrenamiento.ipynb` en VS Code (con la extensión de Jupyter).
- En **Select Kernel** elegir el entorno `venv`.
- Darle a **Run All**.

Al terminar se vuelven a generar los archivos `.pkl` y `respuestas.json` en la carpeta.

También se puede correr desde la terminal:

```
jupyter nbconvert --to notebook --execute --inplace entrenamiento.ipynb
```

### 5. Abrir el chatbot

Con el entorno activado, escribir:

```
streamlit run app.py
```

Se abre solo en el navegador. Si no se abre, entrar a http://localhost:8501

Para cerrarlo, presionar `Ctrl + C` en la terminal.


## Resultados

Entrenamos dos modelos con los mismos datos (80% entrenamiento y 20% prueba) y también los evaluamos con validación cruzada de 5 pliegues:

| Modelo | F1-score (prueba) | F1-score (validación cruzada) |
|---|---|---|
| SVM | 0.88 | 0.84 |
| KNN | 0.84 | 0.76 |

Elegimos **SVM** porque salió mejor en las dos evaluaciones y se equivocó menos (8 errores contra 11 de KNN).

Para el TF-IDF usamos pedazos de 2 a 4 letras en lugar de palabras completas, porque así el modelo entiende aunque la pregunta tenga faltas de ortografía. Con palabras completas el F1 bajaba a 0.76.

El umbral de confianza quedó en 0.30. Si el modelo tiene menos de 30% de seguridad, el chatbot contesta que no entendió la pregunta.


## Información usada

Las respuestas salen de información oficial de la UPQ: la página www.upq.mx, la convocatoria de reinscripción, la convocatoria y las rutas de transporte, el proceso de reposición de credencial y las preguntas frecuentes de la universidad.
