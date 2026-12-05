## 1. IMPORTACIÓN DE LIBRERIAS

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy import stats

# Configuración de página

st.set_page_config(
    page_title="Calidad del Aire en Colombia (PM10 y PM2.5)",
    layout="wide",
)

sns.set_theme(style="whitegrid")

## 2. CARGA Y LIMPIEZA DE DATOS

@st.cache_data
def cargar_datos():
    datos = pd.read_csv("Calidad_del_Aire_en_Colombia.csv")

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

st.title("¿Cómo ha sido la calidad del aire en Colombia del 2011–2025?")
st.write(
    "Este tablero muestra mediciones del IDEAM sobre **PM10** y **PM2.5**, "
    "que son partículas muy pequeñas de polvo, humo o ceniza que flotan en el aire que pueden respirarse y hacer daño a la salud. "
    "El **PM2.5** es aún más fino que el **PM10**."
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
    st.write("Estas gráficas muestran únicamente los datos de **PM10** que cumplen con los filtros seleccionados.")

    # Subconjunto filtrado específicamente para PM10
    dff_pm10 = dff[dff["Variable"] == "PM10"].copy()
    
    if dff_pm10.empty:
        st.warning("Para ver estas gráficas, selecciona **PM10** en el filtro *Contaminante del aire* de la barra lateral.")
    else:
        col_g1, col_g2 = st.columns(2)

        # --- GRÁFICO 1: Cantidad de mediciones por Tipo de Estación ---        
        with col_g1:
            st.subheader("1. ¿De dónde vienen más mediciones de PM10?")
            df_plot_est = dff_pm10.dropna(subset=["Tipo de Estación"])
            orden_est = df_plot_est["Tipo de Estación"].value_counts().index
            
            fig1, ax1 = plt.subplots(figsize=(7, 4.5))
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
                ax1.bar_label(container, fmt="%d", padding=3, fontsize=9)
            ax1.set_title("Cantidad de mediciones de PM10 por tipo de estación", fontsize=11, fontweight="bold")
            ax1.set_xlabel("Tipo de Estación")
            ax1.set_ylabel("Cantidad de mediciones")
            ax1.set_ylim(0, ax1.get_ylim()[1] * 1.12)
            plt.tight_layout()
            
            st.pyplot(fig1)
            st.caption("La gran mayoría de las mediciones provienen de estaciones Fijas, que operan de forma permanente.")

        # --- GRÁFICO 2: Rango habitual y valores altos de Promedio (Boxplot) ---
        with col_g2:
            st.subheader("2. ¿Cuál es el nivel habitual y cuándo hay picos altos?")
            
            fig2, ax2 = plt.subplots(figsize=(7, 4.5))
            sns.boxplot(data=dff_pm10, y="Promedio", color="lightblue", ax=ax2)
            ax2.set_title("Distribución del promedio de PM10 y valores altos", fontsize=11, fontweight="bold")
            ax2.set_ylabel("Concentración promedio (µg/m³)")
            plt.tight_layout()
            
            st.pyplot(fig2)
            st.caption("La caja muestra dónde se concentra la mitad de los datos; los puntos arriba señalan episodios con niveles inusualmente altos.")

        st.markdown("---")
        
        # --- GRÁFICO 3: Tendencia Temporal por Año (PM10) ---
        st.subheader("3. ¿Cómo ha cambiado el PM10 a lo largo de los años?")
        df_temp = dff_pm10.groupby("Año")["Promedio"].mean().reset_index()
        
        fig3, ax3 = plt.subplots(figsize=(10, 4.5))
        sns.lineplot(data=df_temp, x="Año", y="Promedio", marker="o", color="#1e3a8a", linewidth=2.2, ax=ax3)
        ax3.set_title("Promedio anual de PM10 en Colombia", fontsize=12, fontweight="bold")
        ax3.set_xlabel("Año")
        ax3.set_ylabel("Concentración promedio (µg/m³)")
        ax3.set_xticks(sorted(df_temp["Año"].unique()))
        plt.tight_layout()
        
        st.pyplot(fig3)
        st.caption("Se observa una disminución en el promedio anual de PM10 a lo largo del periodo consultado.")

# TAB 3: Validación estadística (PM10 vs PM2.5)

with tab3:
    st.header("¿Los niveles de PM10 y PM2.5 son realmente distintos?")
    st.write(
        "Comparamos el nivel promedio de **PM10** frente al de **PM2.5** para saber si la diferencia "
        "observada es clara o si podría deberse al azar."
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
                "Sí hay una diferencia clara entre el nivel promedio de PM10 y el de PM2.5 "
                "en los datos seleccionados, no parece ser casualidad."
            )
        else:
            st.info(
                "Con los filtros actuales, la diferencia entre PM10 y PM2.5 no es lo suficientemente clara "
                "como para descartar el azar."
            )

        with st.expander("Detalle técnico de la prueba estadística"):
            st.write("Prueba aplicada: t de Student para dos grupos independientes (sin asumir varianzas iguales).")
            st.write(f"Estadístico t: {t_stat:.4f}")
            st.write(f"Valor p (p-value): {p_val:.4e}")
            st.write("Regla usada: se considera diferencia estadísticamente significativa si p-value < 0.05.")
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
    Se revisaron los registros de calidad del aire del IDEAM entre el 2011 y el 2025, para el contaminante **PM10** y comparando su nivel promedio con el contaminante **PM2.5**[cite: 29, 37, 38].

    ### ¿Qué se encontró?
    * **Más datos de estaciones Fijas:** Cerca de 9 de cada 10 mediciones de PM10 vienen de estaciones Fijas, mientras que las Indicativas aportan una porción mucho menor[cite: 44].
    * **Valores altos puntuales:** La mayor parte de las mediciones de PM10 se ubica en un rango moderado, pero existen episodios con concentraciones bastante más altas que elevan el promedio general[cite: 37, 45].
    * **Baja en el tiempo:** A lo largo de los años analizados, el promedio anual de PM10 ha disminuido[cite: 38, 50].
    * **PM10 mayor que PM2.5:** En promedio, el PM10 registra concentraciones más altas que el PM2.5, algo esperado porque el PM10 abarca partículas de mayor tamaño además de las más finas[cite: 37].

    ### ¿Qué significa esto?
    Que el panorama nacional ha mejorado con el tiempo en términos de promedio, pero aún existen momentos o lugares con picos altos de contaminación que merecen atención, especialmente porque las recomendaciones de salud (como las de la OMS) son más exigentes que los promedios más altos registrados[cite: 37, 38]. También conviene tener en cuenta que los datos provienen principalmente de los puntos donde existen estaciones instaladas, por lo que no cubren por igual todo el territorio[cite: 32, 55].

    ### ¿Qué se recomienda?
    * Dar seguimiento cercano a los lugares y épocas donde aparecen los valores más altos de PM10[cite: 37].
    * Complementar estas mediciones con información del clima (como lluvias, vientos o temporadas secas) y del entorno local para entender mejor cuándo se acumulan las partículas, para evitar sacar conclusiones de causa y efecto solo con este gráfico[cite: 37, 39, 57].
    """)
