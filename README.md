# Visualización interactiva sobre Calidad del Aire en Colombia (2011–2025)

## 📌 Descripción del Proyecto  

### Este proyecto corresponde a la tarea final del curso de programación para el análisis de datos. El objetivo fue transformar el EDA desarrollado en la Tarea 3 en un dashboard por medio de la plataforma Streamlit, publicarlo en internet y enfocar su contenido a audiencias no técnicas. 
### Esta herramienta interactiva permite explorar contaminantes ambientales en Colombia, observar los comportamientos del contaminante PM10 a lo largo del tiempo, evidenciar episodios críticos de contaminación y comparar los datos de PM10 frente PM2.5.
---
## 📸 Captura de pantalla del dashboard
![Captura del Dashboard](dashboard_preview.png)
---
## 🌐 Enlace de acceso
* **Aplicación en vivo (Streamlit Cloud):** https://calidad-aire-colombia-pm10.streamlit.app/
---
## ✍ Hallazgos principales del EDA
* La mayoria de las mediciones registradas de PM10 provienen de estaciones de monitoreo de tipo Fija, lo que demuestra que el seguimiento de la calidad del aire en el país se apoya en infraestructura permanente.
* La mayor parte de las mediciones de PM10 se ubica en un rango moderado, pero existen picos criticos de contaminación con concentraciones altas de estas partículas.
* A lo largo de los años analizados el promedio anual de PM10 ha disminuido en Colombia.
* El promedio de PM10 es mayor que el de PM2.5 lo cual respalda la relación de que PM2.5 está retenida dentro del material particulado más grueso.
---
## 📁 Estructura del Repositorio

```text
.
├── .streamlit/
│   └── config.toml                  # Configuración visual del tema (colores y tipografía)
├── app.py                           # Código principal del dashboard en Streamlit
├── Calidad_del_Aire_en_Colombia.csv # Dataset del IDEAM
├── requirements.txt                 # Librerías de Python requeridas para despliegue
└── README.md                        # Documentación general del proyecto
```
---
## 🖥️ Instrucciones de instalación y ejecución local

Si quieres ejecutar este proyecto directamente desde tu computador ten en cuenta lo siguiente:

#### 1. Programas que debes tener instalados
* **Python (versión 3.9 o superior):** es el programa que permite ejecutar el código del tablero. Puedes descargarlo gratis desde [python.org](https://www.python.org/downloads/).
  * *Importante al instalar en Windows:* marca la casilla **"Add Python to PATH"** antes de dar clic en *Install*.
* **Un editor de texto o código (opcional, pero recomendado):** por ejemplo **Visual Studio Code** (gratuito), para ver o abrir los archivos cómodamente.

#### 2. Cómo descargar el repositorio desde GitHub
1. Entra al enlace del **Repositorio de código (GitHub)** del proyecto.
2. Haz clic en el botón verde que dice **`<> Code`**.
3. En el menú que se abre, selecciona **`Download ZIP`**.
4. Busca el archivo descargado en tu carpeta de **Descargas**, haz clic derecho sobre él y elige **"Extraer todo..."** (o descomprimir) para obtener una carpeta normal.

#### 3. Cómo abrir la carpeta en tu computadora
* **En Windows:** abre la carpeta descomprimida, haz clic en la barra de dirección arriba (donde aparece la ruta de la carpeta), escribe `cmd` y presiona **Enter**. Se abrirá una ventana negra (la terminal) ya ubicada en esa carpeta.
* **En Mac:** abre la aplicación **Terminal**, escribe `cd ` (con un espacio al final), arrastra la carpeta del proyecto desde el Finder hacia la ventana de la Terminal y presiona **Enter**.

#### 4. Cómo instalar las herramientas necesarias del proyecto
Dentro de esa ventana de terminal, copia y pega la siguiente instrucción y presiona **Enter**:
```pip install -r requirements.txt```
Esto instalará automáticamente las librerías necesarias (como Streamlit, pandas, seaborn y matplotlib) para que el tablero funcione. Espera a que termine el proceso.

#### 5. Cómo abrir y ver el tablero
Una vez terminada la instalación, escribe en la misma terminal:
```streamlit run app.py```
y presiona Enter.
Después de unos segundos, tu navegador web se abrirá automáticamente mostrando el tablero interactivo funcionando desde tu computadora. (Si no se abre solo, copia la dirección http://localhost:8501 que aparece en la terminal y pégala en tu navegador).

#### ¿Y si solo quieres ver el código o los archivos sin ejecutarlo?
1. Abre la carpeta del proyecto en tu computador.
2. Haz clic derecho sobre el archivo app.py o README.md y selecciona Abrir con > Bloc de notas (en Windows), TextEdit (en Mac) o tu editor favorito para leer su contenido.
3. El archivo de datos Calidad_del_Aire_en_Colombia.csv también puedes abrirlo con Excel o cualquier hoja de cálculo.

## 📝Información del estudiante y entrega

*   Nombre del Estudiante: _Ana Magdalena Garnica Holguin_
*   Curso: PROGRAMACIÓN PARA EL ANÁLISIS DE DATOS
*   Código del curso: 203008069
*   Universidad: UNAD
*   Fecha: _6/12/2026_
