## 1. IMPORTACIÓN DE LIBRERIAS

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy import stats

# Configuración de página

st.set_page_config(
    page_title="Calidad del Aire en Colombia - Contaminantes PM10 y PM2.5",
    layout="wide",
)

sns.set_theme(style="whitegrid")

## 2. CARGA Y LIMPIEZA DE DATOS

@st.cache_data
def cargar_datos(ruta_csv: str = "Calidad_del_Aire_en_Colombia.csv") -> pd.DataFrame:
    datos = pd.read_csv(ruta_csv, encoding="utf-8", low_memory=False)
    
    # Limpieza de tipos de datos y nulos esenciales
    datos["Año"] = pd.to_numeric(datos["Año"], errors="coerce")
    datos["Promedio"] = pd.to_numeric(datos["Promedio"], errors="coerce")
    datos["No. de datos"] = pd.to_numeric(datos["No. de datos"], errors="coerce")

    # Limpieza de registros sin variable, año o promedio
    datos = datos.dropna(subset=["Variable", "Año", "Promedio"]).copy()
    datos["Año"] = datos["Año"].astype(int)

    # Manejo de nulos en Tipo de Estación
    datos["Tipo de Estación"] = datos["Tipo de Estación"].fillna("Sin especificar").astype(str)

    return datos

datos = cargar_datos()

## 3. FILTROS EN LA BARRA LATERAL (SIDEBAR)
with st.sidebar:
    st.header("Explora los datos")
    st.caption("Usa estos filtros para cambiar lo que ves en la pantalla.")

    # Multiselect de Variables: Por defecto PM10 y PM2.5 activos para permitir la Prueba T
    variables_disp = sorted(datos["Variable"].unique())
    default_vars = [v for v in ["PM10", "PM2.5"] if v in variables_disp]
    if not default_vars:
        default_vars = variables_disp[:2]
        
    vars_sel = st.multiselect(
        "Contaminante del aire", 
        variables_disp, 
        default=default_vars,
        help="Deja marcados PM10 y PM2.5 para poder compararlos en la pestaña de Comparación."
    )

    # Filtro de Tipo de Estación
    estaciones_disp = sorted(datos["Tipo de Estación"].unique())
    est_sel = st.multiselect(
        "Tipo de estación de monitoreo",
        estaciones_disp,
        default=estaciones_disp,
        help="Las estaciones Fijas miden de forma continua; las Indicativas apoyan con mediciones más puntuales.",
    )

    # Filtro numérico de Promedio
    min_prom, max_prom = float(datos["Promedio"].min()), float(datos["Promedio"].max())
    rango_prom = st.slider(
        "Nivel promedio (µg/m³)",
        min_value=min_prom,
        max_value=max_prom,
        value=(min_prom, max_prom),
        help="µg/m³ significa microgramos por metro cúbico de aire: cuánto material hay suspendido en el aire.",
    )
    
    # Filtro temporal por Año
    min_anio, max_anio = int(datos["Año"].min()), int(datos["Año"].max())
    rango_anio = st.slider(
        "Años a consultar",
        min_value=min_anio,
        max_value=max_anio,
        value=(min_anio, max_anio)
    )

# Construcción de la tabla filtrada dff
dff = datos[
    datos["Variable"].isin(vars_sel)
    & datos["Tipo de Estación"].isin(est_sel)
    & datos["Promedio"].between(*rango_prom)
    & datos["Año"].between(*rango_anio)
].copy()

# Validación de tabla vacía
if dff.empty:
    st.warning("No hay registros que cumplan con los filtros elegidos. Prueba ampliar los rangos o marcar más opciones.")
    st.stop()

## 4. TITULO Y MÉTRICAS CLAVE

st.title(f"¿Cómo ha sido la calidad del aire en Colombia ({rango_anio[0]}–{rango_anio[1]})?")
st.write(
    "Este tablero presenta las mediciones del IDEAM (Instituto de Estudios Ambientales) sobre los contaminantes **PM10** y **PM2.5** en Colombia. "
    "Estos contaminantes son partículas muy pequeñas de polvo, humo o ceniza que flotan en el aire que pueden respirarse y hacer daño a la salud. "
    "El contaminante **PM2.5** (2 micras) es aún más pequeño que el contaminante**PM10** (10 micras)."
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Mediciones mostradas", f"{len(dff):,}")
c2.metric("Concentración promedio", f"{dff['Promedio'].mean():.2f} µg/m³")
c3.metric("Valor central (mediana)", f"{dff['Promedio'].median():.2f} µg/m³")

# Muestra el total de estaciones únicas en los datos filtrados
estaciones_unicas = dff["Estación"].nunique() if "Estación" in dff.columns else dff["ID Estacion"].nunique()
c4.metric("Puntos de medición", estaciones_unicas)

st.markdown("---")

## 5. ORGANIZACIÓN DE SECCIONES EN PESTAÑAS (TABS)

tab1, tab2, tab3, tab4 = st.tabs([
    "Datos y resúmenes",
    "Gráficas de PM10",
    "Comparación PM10 vs PM2.5",
    "Qué nos dicen los datos",
])

# TAB 1: Exploración de datos
with tab1:
    st.header("Tabla de mediciones según tus filtros")
    st.write("Aquí puedes ver una muestra de los registros filtrados y cómo se comportan según el contaminante y el tipo de estación.")
    st.dataframe(dff.head(100), use_container_width=True)
    
    col_exp1, col_exp2 = st.columns(2)
    with col_exp1:
        st.subheader("Resumen de niveles por contaminante")
        resumen_var = dff.groupby("Variable")["Promedio"].agg(
            Mediciones="count",
            Promedio="mean",
            Valor_central="median",
            Minimo="min",
            Maximo="max",
        ).round(2)
        st.dataframe(resumen_var, use_container_width=True)

    with col_exp2:
        st.subheader("Cantidad de mediciones por tipo de estación")
        st.dataframe(
            dff["Tipo de Estación"].value_counts().rename("Cantidad de mediciones"),
            use_container_width=True,
        )

# TAB 2 : Visualizaciones (Enfocadas en PM10)
with tab2:
    st.header("Tres datos importantes de PM10")
    st.write("Estas gráficas muestran únicamente los datos del contaminante **PM10** que cumplen con los filtros seleccionados.")

    # Subconjunto filtrado específicamente para PM10
    dff_pm10 = dff[dff["Variable"] == "PM10"].copy()
    
    if dff_pm10.empty:
        st.warning("Para ver estas gráficas, selecciona **PM10** en el filtro *Contaminante del aire* de la barra lateral.")
    else:
        col_g1, col_g2 = st.columns(2)

        # --- GRÁFICO 1: Cantidad de mediciones por Tipo de Estación ---        
        with col_g1:
            st.subheader("1. ¿Qué tipo de estaciones miden el PM10?")
            df_plot_est = dff_pm10.dropna(subset=["Tipo de Estación"])
            orden_est = df_plot_est["Tipo de Estación"].value_counts().index
            
            fig1, ax1 = plt.subplots(figsize=(5, 3))
            sns.countplot(
                data=df_plot_est, 
                x="Tipo de Estación", 
                order=orden_est, 
                hue="Tipo de Estación", 
                palette="viridis", 
                ax=ax1, 
                legend=False
            )
            for container in ax1.containers:
                ax1.bar_label(container, fmt="%d", padding=2, fontsize=9)
            ax1.set_title("Cantidad de mediciones de PM10 por tipo de estación", fontsize=10, fontweight="bold")
            ax1.set_xlabel("Tipo de Estación", fontsize=9)
            ax1.set_ylabel("Cantidad de mediciones", fontsize=9)
            # Sin líneas horizontales y muescas visibles solo en el eje Y
            ax1.tick_params(axis="x", labelsize=9, bottom=False)
            ax1.tick_params(axis="y", which="both", direction="out", length=4, width=1, labelsize=9, left=True)
            ax1.set_ylim(0, ax1.get_ylim()[1] * 1.12)
            ax1.grid(False)
            plt.tight_layout()        
            
            st.pyplot(fig1, use_container_width=False)
            st.markdown("📌 **Lectura:**  La gran mayoría de las mediciones provienen de estaciones Fijas, que operan de forma permanente.")
                       
        # --- GRÁFICO 2: Rango habitual y valores altos de Promedio (Boxplot) ---
        with col_g2:
            st.subheader("2. ¿Cuáles son los valores habituales de PM10?")
            
            fig2, ax2 = plt.subplots(figsize=(5, 3))
            sns.boxplot(data=dff_pm10, y="Promedio", color="lightblue", width=0.45, ax=ax2)
            ax2.set_title("Distribución de los datos de PM10", fontsize=10, fontweight="bold")
            ax2.set_ylabel("Concentración promedio (µg/m³)", fontsize=9)
            # Sin líneas horizontales; muescas visibles solo en el eje Y
            ax2.tick_params(axis="y", which="both", direction="out", length=4, width=1, labelsize=9, left=True,)
            ax2.tick_params(axis="x", which="both", bottom=False)
            ax2.grid(False)
            plt.tight_layout()
           
            st.pyplot(fig2, use_container_width=False)
            st.markdown("📌 **Lectura:** La caja azul encierra la mitad de las mediciones habituales y los puntos superiores indican niveles inusualmente altos o picos de PM10.")

        st.markdown("---")
        
        # --- GRÁFICO 3: Tendencia Temporal por Año (PM10) ---
        col_center1, col_center2, col_center3 = st.columns([1, 8, 1])
        with col_center2:
            st.subheader("3. ¿Cómo ha cambiado la concentración del PM10 a lo largo de los años?")
            df_temp = (dff_pm10.groupby("Año")["Promedio"].mean().reset_index().sort_values("Año"))

            fig3, ax3 = plt.subplots(figsize=(8, 3.8))
            sns.lineplot(data=df_temp, x="Año", y="Promedio", marker="o", color="#1e3a8a", linewidth=2.2, ax=ax3)
            # Marcas en el eje X
            anios = sorted(df_temp["Año"].unique())
            ax3.set_xticks(anios)
            ax3.set_xticklabels([str(a) for a in anios], fontsize=9)
            # Marcas en el eje Y
            paso_y = 5
            y_min = np.floor(df_temp["Promedio"].min() / paso_y) * paso_y
            y_max = np.ceil(df_temp["Promedio"].max() / paso_y) * paso_y
            yticks_vals = np.arange(y_min, y_max + paso_y, paso_y)
            ax3.set_yticks(yticks_vals)
            ax3.set_yticklabels([f"{y:g}" for y in yticks_vals], fontsize=9)
            ax3.grid(False)
            ax3.tick_params(axis="both", which="both", direction="out", length=5, width=1.2, color="#1e3a8a", bottom=True, left=True,)        
            ax3.set_title("Promedio anual de PM10 en Colombia", fontsize=12, fontweight="bold")
            ax3.set_xlabel("Año de monitoreo", fontsize=10)
            ax3.set_ylabel("Concentración promedio (µg/m³)", fontsize=10)
            plt.tight_layout()

            st.pyplot(fig3)
            st.markdown("📌 **Lectura:** Se ve una disminución del promedio anual nacional de PM10 durante el periodo del 2011 al 2025.")

# TAB 3: Validación estadística (PM10 vs PM2.5)

with tab3:
    st.header("¿Hay diferencia entre las concentraciones de PM10 y PM2.5?")
    st.write(
        "Comparamos el nivel promedio de concentraciones de **PM10** y **PM2.5** para saber si la diferencia observada es clara o si podría deberse al azar."
    )

    grupo_pm10 = dff.loc[dff["Variable"] == "PM10", "Promedio"].dropna()
    grupo_pm25 = dff.loc[dff["Variable"] == "PM2.5", "Promedio"].dropna()
    
    if len(grupo_pm10) >= 2 and len(grupo_pm25) >= 2:
        t_stat, p_val = stats.ttest_ind(grupo_pm10, grupo_pm25, equal_var=False)
        
        col_t1, col_t2 = st.columns(2)
        col_t1.metric(f"Promedio de PM10 ({len(grupo_pm10):,} mediciones)", f"{grupo_pm10.mean():.2f} µg/m³")
        col_t2.metric(f"Promedio de PM2.5 ({len(grupo_pm25):,} mediciones)", f"{grupo_pm25.mean():.2f} µg/m³")
         
        if p_val < 0.05:
            st.success(
                "Los datos muestran una diferencia clara entre el PM10 y el PM2,5"
            )
        else:
            st.info(
                "Con los filtros actuales, la diferencia entre PM10 y PM2.5 no es lo suficientemente clara para descartar la casualidad."
            )

        with st.expander("Detalle técnico de la prueba estadística"):
            st.write("Prueba aplicada: t de Student para dos grupos independientes (sin asumir varianzas iguales).")
            st.write(f"Estadístico t: {t_stat:.4f}")
            st.write(f"Valor p (p-value): {p_val:.4e}")
            st.write("Criterio: si p-value < 0.05, se rechaza la hipótesis nula de promedios iguales.")
    else:
        st.warning(
            "Para hacer esta comparación se necesitan datos tanto de **PM10** como de **PM2.5**. "
            "Revisa los filtros de la barra lateral."
        )
# TAB 4: Hallazgos y narrativa

with tab4:
    st.header("En pocas palabras")
    st.markdown("""
    ### ¿Qué se analizó?
    Se revisaron los registros de calidad del aire del IDEAM entre el año 2011 y el 2025, para el contaminante **PM10** y comparando su nivel promedio con el contaminante **PM2.5**.

    ### ¿Qué se encontró?
    * **Predominio de monitoreo continuo:** cerca del **90%** de las mediciones registradas de PM10 provienen de estaciones de monitoreo de tipo **Fija**, lo que demuestra que el seguimiento de la calidad del aire en el país se apoya en infraestructura permanente.
    * **Valores altos puntuales:** la mayor parte de las mediciones de PM10 se ubica en un rango moderado, pero existen picos con concentraciones bastante más altas que elevan el promedio general.
    * **Descenso de la cantidad de PM10:** a lo largo de los años analizados, el promedio anual de PM10 ha disminuido.
    * **PM10 mayor que PM2.5:** el promedio de PM10 es mayor que el de PM2.5 y es necesario recordar que PM2.5 hace parte de PM10.

    ### ¿Qué significa esto?
    Aunque los datos se ubican dentro de los valores permisibles fijados por la norma colombiana (Resolución 2254 de 2017: 50 µg/m³ para PM10), la presencia constante de picos elevados podrían implicar riesgos para la salud respiratoria. Y, además, las concentraciones registradas se mantienen por encima de las recomendaciones de la Organización Mundial de la Salud (15 µg/m³).

    ### ¿Qué se recomienda?
    * Dar seguimiento cercano a los lugares y épocas donde aparecen los valores más altos de PM10.
    * Complementar estas mediciones con información del clima (como lluvias, vientos o temporadas secas) y del entorno local para entender mejor cuándo se acumulan las partículas, para evitar sacar conclusiones de causa y efecto.
    """)
