import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import io
from PIL import Image

# Configuración de la página
st.set_page_config(
    page_title="Sistema de Monitoreo Industrial",
    page_icon="🏭",
    layout="wide"
)

image1 = Image.open('logo.png')
row1_1, row1_2= st.columns((1, 3))
# with row1_1:
#         imagelp2 = Image.open('predictor2.png')
#         new_image5=imagelp2.resize((120, 40))
#         st.image(new_image5)
#         st.markdown('Dev App by [Smart](https://ia.saineco.com//)')
#         #st.image(new_image2)

with row1_2:
        imagelp = Image.open('predictor.png')
        imagelp2 = Image.open('predictor2.png')
        new_image3=imagelp.resize((240, 80))
        new_image4=imagelp2.resize((240, 80))
        # Título principal
        st.title("🏭 Sistema de Monitoreo Industrial")
        st.markdown("### Gestión Inteligente de Anomalías")

with row1_1:
        st.image(image1)
        st.markdown('Dev App by [SAINECO](https://ia.saineco.com//)')


# Sidebar para navegación
st.sidebar.title("Panel de Control")
modulo = st.sidebar.radio(
    "Seleccionar Módulo:",
    ["📊 Dashboard General", "⚡ Productividad", "🎯 Calidad", "💡 Recursos Energéticos"]
)

# Funciones auxiliares
def generar_datos_simulados(tipo, n_puntos=100):
    """Datos en linea """
    timestamps = [datetime.now() - timedelta(minutes=i) for i in range(n_puntos, 0, -1)]
    
    if tipo == "presion":
        # Presión hidráulica con anomalías ocasionales
        base = np.random.normal(150, 5, n_puntos)
        anomalias = np.random.choice([0, 1], n_puntos, p=[0.95, 0.05])
        valores = base + anomalias * np.random.uniform(20, 40, n_puntos)
    elif tipo == "temperatura":
        # Temperatura del horno con variaciones
        base = np.random.normal(180, 0.5, n_puntos)
        anomalias = np.random.choice([0, 1], n_puntos, p=[0.92, 0.08])
        valores = base + anomalias * np.random.uniform(2, 4, n_puntos)
    else:  # consumo
        # Consumo energético con picos
        base = np.random.normal(100, 3, n_puntos)
        anomalias = np.random.choice([0, 1], n_puntos, p=[0.90, 0.10])
        valores = base + anomalias * np.random.uniform(10, 20, n_puntos)
    
    return pd.DataFrame({
        'timestamp': timestamps,
        'valor': valores
    })

def detectar_anomalias_presion(df, umbral_cambio=15):
    """Detecta afectaciones en el ciclo por cambios de presión"""
    df['anomalia'] = False
    df['ciclo_afectado'] = 0
    
    media = df['valor'].mean()
    std = df['valor'].std()
    
    # Detectar valores fuera de rango normal
    df['anomalia'] = (df['valor'] > media + 2*std) | (df['valor'] < media - 2*std)
    
    # Calcular impacto en ciclo (segundos adicionales)
    df['ciclo_afectado'] = df.apply(
        lambda row: abs(row['valor'] - media) * 0.1 if row['anomalia'] else 0,
        axis=1
    )
    
    return df

def detectar_anomalias_temperatura(df, umbral=2):
    """Detecta variaciones de temperatura que afectan calidad"""
    df['anomalia'] = False
    df['riesgo_lote'] = 'Ninguno'
    
    temp_objetivo = 180  # Temperatura objetivo del horno
    
    df['desviacion'] = abs(df['valor'] - temp_objetivo)
    df['anomalia'] = df['desviacion'] >= umbral
    
    df['riesgo_lote'] = df['desviacion'].apply(
        lambda x: 'Alto' if x >= 3 else ('Medio' if x >= umbral else 'Bajo')
    )
    
    return df

def detectar_anomalias_consumo(df, umbral_porcentaje=10):
    """Detecta consumo energético excesivo"""
    df['anomalia'] = False
    df['exceso_porcentaje'] = 0
    
    consumo_base = df['valor'].quantile(0.5)  # Mediana como referencia
    umbral_valor = consumo_base * (1 + umbral_porcentaje/100)
    
    df['anomalia'] = df['valor'] > umbral_valor
    df['exceso_porcentaje'] = ((df['valor'] - consumo_base) / consumo_base * 100).clip(lower=0)
    
    return df

# DASHBOARD GENERAL
if modulo == "📊 Dashboard General":
    st.header("Dashboard General del Sistema")
    
    col1, col2, col3 = st.columns(3)
    
    # Simular datos para métricas
    with col1:
        st.metric(
            label="⚡ Productividad",
            value="94.2%",
            delta="-2.1%",
            delta_color="inverse"
        )
        st.info("3 ciclos con afectaciones detectadas")
    
    with col2:
        st.metric(
            label="🎯 Calidad",
            value="96.8%",
            delta="1.2%"
        )
        st.warning("2 alertas de temperatura activas")
    
    with col3:
        st.metric(
            label="💡 Eficiencia Energética",
            value="88.5%",
            delta="-5.3%",
            delta_color="inverse"
        )
        st.error("4 picos de consumo detectados")
    
    st.markdown("---")
    
    # Resumen de alertas
    st.subheader("📢 Alertas Activas")
    
    alertas_df = pd.DataFrame({
        'Tipo': ['Productividad', 'Calidad', 'Calidad', 'Recursos'],
        'Descripción': [
            'Presión hidráulica elevada en Inyectora #2',
            'Temperatura horno +2.3°C sobre objetivo',
            'Lote #4523 en riesgo por variación térmica',
            'Consumo motor principal +12% sobre baseline'
        ],
        'Severidad': ['Media', 'Alta', 'Alta', 'Media'],
        'Hora': ['08:45', '09:12', '09:15', '09:30']
    })
    
    st.dataframe(alertas_df, use_container_width=True)

# MÓDULO PRODUCTIVIDAD
elif modulo == "⚡ Productividad":
    st.header("Módulo de Productividad - Inyectoras")
    
    st.markdown("""
    **Objetivo:** Detectar afectaciones del ciclo total (en segundos) analizando la presión hidráulica de la inyectora.
    """)
    
    # Opciones de entrada
    col1, col2 = st.columns([2, 1])
    
    with col1:
        opcion_datos = st.radio(
            "Fuente de datos:",
            ["📊 Datos en línea", "📁 Cargar archivo CSV"]
        )
    
    with col2:
        umbral_presion = st.slider(
            "Umbral de alerta (bar):",
            min_value=5,
            max_value=30,
            value=15,
            help="Diferencia de presión que genera alerta"
        )
    
    # Cargar o generar datos
    if opcion_datos == "📁 Cargar archivo CSV":
        uploaded_file = st.file_uploader(
            "Cargar CSV (columnas: timestamp, presion_bar)",
            type=['csv']
        )
        if uploaded_file:
            df_presion = pd.read_csv(uploaded_file)
            df_presion['timestamp'] = pd.to_datetime(df_presion['timestamp'])
            df_presion = df_presion.rename(columns={'presion_bar': 'valor'})
        else:
            st.info("👆 Carga un archivo CSV o usa datos en línea")
            st.stop()
    else:
        n_puntos = st.slider("Número de mediciones:", 50, 500, 200)
        df_presion = generar_datos_simulados("presion", n_puntos)
    
    # Procesar datos
    df_presion = detectar_anomalias_presion(df_presion, umbral_presion)
    
    # Métricas
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        presion_actual = df_presion['valor'].iloc[-1]
        st.metric("Presión Actual", f"{presion_actual:.1f} bar")
    
    with col2:
        anomalias = df_presion['anomalia'].sum()
        st.metric("Anomalías Detectadas", anomalias)
    
    with col3:
        tiempo_perdido = df_presion['ciclo_afectado'].sum()
        st.metric("Tiempo Perdido", f"{tiempo_perdido:.0f} seg")
    
    with col4:
        eficiencia = ((len(df_presion) - anomalias) / len(df_presion)) * 100
        st.metric("Eficiencia", f"{eficiencia:.1f}%")
    
    # Gráfico principal
    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=('Presión Hidráulica en el Tiempo', 'Impacto en Ciclo (segundos)'),
        vertical_spacing=0.12,
        row_heights=[0.6, 0.4]
    )
    
    # Gráfico de presión
    fig.add_trace(
        go.Scatter(
            x=df_presion['timestamp'],
            y=df_presion['valor'],
            mode='lines',
            name='Presión',
            line=dict(color='blue', width=2)
        ),
        row=1, col=1
    )
    
    # Marcar anomalías
    df_anomalias = df_presion[df_presion['anomalia']]
    if not df_anomalias.empty:
        fig.add_trace(
            go.Scatter(
                x=df_anomalias['timestamp'],
                y=df_anomalias['valor'],
                mode='markers',
                name='Anomalías',
                marker=dict(color='red', size=10, symbol='x')
            ),
            row=1, col=1
        )
    
    # Líneas de referencia
    media = df_presion['valor'].mean()
    std = df_presion['valor'].std()
    
    fig.add_hline(y=media, line_dash="dash", line_color="green", 
                  annotation_text="Media", row=1, col=1)
    fig.add_hline(y=media + 2*std, line_dash="dot", line_color="orange", row=1, col=1)
    fig.add_hline(y=media - 2*std, line_dash="dot", line_color="orange", row=1, col=1)
    
    # Gráfico de impacto en ciclo
    fig.add_trace(
        go.Bar(
            x=df_presion['timestamp'],
            y=df_presion['ciclo_afectado'],
            name='Segundos adicionales',
            marker_color='red'
        ),
        row=2, col=1
    )
    
    fig.update_xaxes(title_text="Tiempo", row=2, col=1)
    fig.update_yaxes(title_text="Presión (bar)", row=1, col=1)
    fig.update_yaxes(title_text="Segundos", row=2, col=1)
    
    fig.update_layout(height=700, showlegend=True)
    st.plotly_chart(fig, use_container_width=True)
    
    # Tabla de eventos
    if not df_anomalias.empty:
        st.subheader("⚠️ Eventos Detectados")
        tabla_eventos = df_anomalias[['timestamp', 'valor', 'ciclo_afectado']].copy()
        tabla_eventos.columns = ['Hora', 'Presión (bar)', 'Impacto en Ciclo (seg)']
        tabla_eventos['Hora'] = tabla_eventos['Hora'].dt.strftime('%Y-%m-%d %H:%M:%S')
        st.dataframe(tabla_eventos, use_container_width=True)

# MÓDULO CALIDAD
elif modulo == "🎯 Calidad":
    st.header("Módulo de Calidad - Control de Hornos")
    
    st.markdown("""
    **Objetivo:** Detectar variaciones de temperatura ≥2°C que puedan generar lotes defectuosos.
    """)
    
    # Opciones de entrada
    col1, col2 = st.columns([2, 1])
    
    with col1:
        opcion_datos = st.radio(
            "Fuente de datos:",
            ["📊 Datos en línea", "📁 Cargar archivo CSV"],
            key="calidad_datos"
        )
    
    with col2:
        temp_objetivo = st.number_input(
            "Temperatura objetivo (°C):",
            min_value=100,
            max_value=300,
            value=180
        )
        umbral_temp = st.slider(
            "Umbral de alerta (°C):",
            min_value=1.0,
            max_value=5.0,
            value=2.0,
            step=0.5
        )
    
    # Cargar o generar datos
    if opcion_datos == "📁 Cargar archivo CSV":
        uploaded_file = st.file_uploader(
            "Cargar CSV (columnas: timestamp, temperatura_c)",
            type=['csv'],
            key="calidad_upload"
        )
        if uploaded_file:
            df_temp = pd.read_csv(uploaded_file)
            df_temp['timestamp'] = pd.to_datetime(df_temp['timestamp'])
            df_temp = df_temp.rename(columns={'temperatura_c': 'valor'})
        else:
            st.info("👆 Carga un archivo CSV o usa datos en línea")
            st.stop()
    else:
        n_puntos = st.slider("Número de mediciones:", 50, 500, 200, key="calidad_puntos")
        df_temp = generar_datos_simulados("temperatura", n_puntos)
    
    # Procesar datos
    df_temp = detectar_anomalias_temperatura(df_temp, umbral_temp)
    
    # Métricas
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        temp_actual = df_temp['valor'].iloc[-1]
        st.metric("Temperatura Actual", f"{temp_actual:.1f}°C")
    
    with col2:
        anomalias = df_temp['anomalia'].sum()
        st.metric("Alertas Detectadas", anomalias)
    
    with col3:
        lotes_riesgo = (df_temp['riesgo_lote'] == 'Alto').sum()
        st.metric("Lotes en Riesgo Alto", lotes_riesgo)
    
    with col4:
        conformidad = ((len(df_temp) - anomalias) / len(df_temp)) * 100
        st.metric("Conformidad", f"{conformidad:.1f}%")
    
    # Gráfico principal
    fig = go.Figure()
    
    # Temperatura normal
    df_normal = df_temp[~df_temp['anomalia']]
    fig.add_trace(
        go.Scatter(
            x=df_normal['timestamp'],
            y=df_normal['valor'],
            mode='lines+markers',
            name='Temperatura Normal',
            line=dict(color='green', width=2),
            marker=dict(size=4)
        )
    )
    
    # Temperaturas anómalas
    df_anomalias = df_temp[df_temp['anomalia']]
    if not df_anomalias.empty:
        fig.add_trace(
            go.Scatter(
                x=df_anomalias['timestamp'],
                y=df_anomalias['valor'],
                mode='markers',
                name='Fuera de Especificación',
                marker=dict(color='red', size=10, symbol='diamond')
            )
        )
    
    # Líneas de especificación
    fig.add_hline(y=temp_objetivo, line_dash="solid", line_color="blue", 
                  annotation_text=f"Objetivo: {temp_objetivo}°C")
    fig.add_hline(y=temp_objetivo + umbral_temp, line_dash="dash", 
                  line_color="orange", annotation_text=f"+{umbral_temp}°C")
    fig.add_hline(y=temp_objetivo - umbral_temp, line_dash="dash", 
                  line_color="orange", annotation_text=f"-{umbral_temp}°C")
    
    fig.update_layout(
        title="Control de Temperatura del Horno",
        xaxis_title="Tiempo",
        yaxis_title="Temperatura (°C)",
        height=500,
        hovermode='x unified'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Distribución de riesgo
    st.subheader("📊 Distribución de Riesgo de Lotes")
    
    riesgo_counts = df_temp['riesgo_lote'].value_counts()
    
    fig_pie = go.Figure(data=[go.Pie(
        labels=riesgo_counts.index,
        values=riesgo_counts.values,
        marker=dict(colors=['#00CC96', '#FFA15A', '#EF553B'])
    )])
    
    fig_pie.update_layout(height=400)
    st.plotly_chart(fig_pie, use_container_width=True)
    
    # Tabla de eventos críticos
    if not df_anomalias.empty:
        st.subheader("🚨 Eventos Críticos Detectados")
        tabla_criticos = df_anomalias[['timestamp', 'valor', 'desviacion', 'riesgo_lote']].copy()
        tabla_criticos.columns = ['Hora', 'Temperatura (°C)', 'Desviación (°C)', 'Nivel de Riesgo']
        tabla_criticos['Hora'] = tabla_criticos['Hora'].dt.strftime('%Y-%m-%d %H:%M:%S')
        st.dataframe(tabla_criticos, use_container_width=True)

# MÓDULO RECURSOS
elif modulo == "💡 Recursos Energéticos":
    st.header("Módulo de Recursos - Consumo Energético")
    
    st.markdown("""
    **Objetivo:** Detectar variaciones >10% en el consumo energético de los motores.
    """)
    
    # Opciones de entrada
    col1, col2 = st.columns([2, 1])
    
    with col1:
        opcion_datos = st.radio(
            "Fuente de datos:",
            ["📊 Datos en línea", "📁 Cargar archivo CSV"],
            key="recursos_datos"
        )
    
    with col2:
        umbral_consumo = st.slider(
            "Umbral de exceso (%):",
            min_value=5,
            max_value=30,
            value=10,
            help="Porcentaje de consumo adicional para generar alerta"
        )
    
    # Cargar o generar datos
    if opcion_datos == "📁 Cargar archivo CSV":
        uploaded_file = st.file_uploader(
            "Cargar CSV (columnas: timestamp, consumo_kw)",
            type=['csv'],
            key="recursos_upload"
        )
        if uploaded_file:
            df_consumo = pd.read_csv(uploaded_file)
            df_consumo['timestamp'] = pd.to_datetime(df_consumo['timestamp'])
            df_consumo = df_consumo.rename(columns={'consumo_kw': 'valor'})
        else:
            st.info("👆 Carga un archivo CSV o usa datos en línea")
            st.stop()
    else:
        n_puntos = st.slider("Número de mediciones:", 50, 500, 200, key="recursos_puntos")
        df_consumo = generar_datos_simulados("consumo", n_puntos)
    
    # Procesar datos
    df_consumo = detectar_anomalias_consumo(df_consumo, umbral_consumo)
    
    # Métricas
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        consumo_actual = df_consumo['valor'].iloc[-1]
        st.metric("Consumo Actual", f"{consumo_actual:.1f} kW")
    
    with col2:
        picos = df_consumo['anomalia'].sum()
        st.metric("Picos Detectados", picos)
    
    with col3:
        consumo_base = df_consumo['valor'].quantile(0.5)
        exceso_total = df_consumo[df_consumo['anomalia']]['valor'].sum() - (consumo_base * picos)
        st.metric("Exceso Total", f"{exceso_total:.0f} kW")
    
    with col4:
        eficiencia = ((len(df_consumo) - picos) / len(df_consumo)) * 100
        st.metric("Eficiencia", f"{eficiencia:.1f}%")
    
    # Gráfico principal
    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=('Consumo Energético en el Tiempo', 'Exceso de Consumo (%)'),
        vertical_spacing=0.12,
        row_heights=[0.6, 0.4]
    )
    
    # Gráfico de consumo
    fig.add_trace(
        go.Scatter(
            x=df_consumo['timestamp'],
            y=df_consumo['valor'],
            mode='lines',
            name='Consumo',
            line=dict(color='blue', width=2),
            fill='tozeroy',
            fillcolor='rgba(0, 100, 255, 0.2)'
        ),
        row=1, col=1
    )
    
    # Marcar picos
    df_picos = df_consumo[df_consumo['anomalia']]
    if not df_picos.empty:
        fig.add_trace(
            go.Scatter(
                x=df_picos['timestamp'],
                y=df_picos['valor'],
                mode='markers',
                name='Picos de Consumo',
                marker=dict(color='red', size=12, symbol='triangle-up')
            ),
            row=1, col=1
        )
    
    # Línea de consumo base
    fig.add_hline(y=consumo_base, line_dash="dash", line_color="green", 
                  annotation_text=f"Base: {consumo_base:.1f} kW", row=1, col=1)
    
    # Umbral de alerta
    umbral_valor = consumo_base * (1 + umbral_consumo/100)
    fig.add_hline(y=umbral_valor, line_dash="dot", line_color="orange", 
                  annotation_text=f"Umbral +{umbral_consumo}%", row=1, col=1)
    
    # Gráfico de exceso porcentual
    fig.add_trace(
        go.Bar(
            x=df_consumo['timestamp'],
            y=df_consumo['exceso_porcentaje'],
            name='Exceso %',
            marker_color=df_consumo['anomalia'].map({True: 'red', False: 'lightblue'})
        ),
        row=2, col=1
    )
    
    fig.add_hline(y=umbral_consumo, line_dash="dash", line_color="red", row=2, col=1)
    
    fig.update_xaxes(title_text="Tiempo", row=2, col=1)
    fig.update_yaxes(title_text="Consumo (kW)", row=1, col=1)
    fig.update_yaxes(title_text="Exceso (%)", row=2, col=1)
    
    fig.update_layout(height=700, showlegend=True)
    st.plotly_chart(fig, use_container_width=True)
    
    # Análisis de costos
    st.subheader("💰 Análisis de Costos")
    
    col1, col2 = st.columns(2)
    
    with col1:
        costo_kwh = st.number_input(
            "Costo por kWh (COP):",
            min_value=100,
            max_value=1000,
            value=500,
            step=50
        )
    
    with col2:
        horas_operacion = st.number_input(
            "Horas de operación/día:",
            min_value=1,
            max_value=24,
            value=16
        )
    
    # Calcular costos
    consumo_promedio = df_consumo['valor'].mean()
    consumo_exceso = df_consumo[df_consumo['anomalia']]['valor'].mean() if picos > 0 else 0
    
    costo_normal_hora = consumo_base * costo_kwh
    costo_con_picos = consumo_promedio * costo_kwh
    sobrecosto_hora = costo_con_picos - costo_normal_hora
    sobrecosto_dia = sobrecosto_hora * horas_operacion
    sobrecosto_mes = sobrecosto_dia * 30
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Sobrecosto por Hora", f"${sobrecosto_hora:,.0f} COP")
    with col2:
        st.metric("Sobrecosto por Día", f"${sobrecosto_dia:,.0f} COP")
    with col3:
        st.metric("Proyección Mensual", f"${sobrecosto_mes:,.0f} COP")
    
    # Tabla de picos
    if not df_picos.empty:
        st.subheader("⚡ Picos de Consumo Detectados")
        tabla_picos = df_picos[['timestamp', 'valor', 'exceso_porcentaje']].copy()
        tabla_picos.columns = ['Hora', 'Consumo (kW)', 'Exceso (%)']
        tabla_picos['Hora'] = tabla_picos['Hora'].dt.strftime('%Y-%m-%d %H:%M:%S')
        tabla_picos['Exceso (%)'] = tabla_picos['Exceso (%)'].round(1)
        st.dataframe(tabla_picos, use_container_width=True)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <p>Sistema de Monitoreo Industrial v1.0 | Desarrollado con Streamlit</p>
</div>
""", unsafe_allow_html=True)