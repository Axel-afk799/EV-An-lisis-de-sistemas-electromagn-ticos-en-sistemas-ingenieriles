import io

import numpy as np
import matplotlib.pyplot as plt
import streamlit as st

st.set_page_config(page_title="Generador eléctrico", page_icon="⚡", layout="wide")

st.title("⚡ Simulador de generador: fem inducida")

# Parámetros (barra lateral)
st.sidebar.header("Parámetros del prototipo")

N = st.sidebar.number_input("Número de vueltas (N)", min_value=1, value=50, step=1)

st.sidebar.subheader("Área de la espira")
modo_area = st.sidebar.radio("Cómo ingresar el área", ["Por lados", "Área directa"],
                             horizontal=True)
if modo_area == "Por lados":
    lado_a = st.sidebar.number_input("Lado 1 [cm]", min_value=0.1, value=3.0, step=0.1)
    lado_b = st.sidebar.number_input("Lado 2 [cm]", min_value=0.1, value=4.0, step=0.1)
    A = (lado_a / 100) * (lado_b / 100)  # m²
else:
    area_cm2 = st.sidebar.number_input("Área [cm²]", min_value=0.01, value=12.0,
                                       step=0.5, format="%.2f")
    A = area_cm2 / 1e4  # m²
st.sidebar.caption(f"Área usada: {A * 1e4:.2f} cm² = {A:.6f} m²")

B = st.sidebar.number_input("Campo magnético B [T]", min_value=0.001, value=0.15,
                            step=0.01, format="%.3f")
f = st.sidebar.number_input("Frecuencia de rotación [Hz]", min_value=0.1, value=10.0,
                            step=0.5)
st.sidebar.caption(f"{f * 60:.0f} RPM")

T_total = st.sidebar.slider("Tiempo simulado [s]", 0.1, 2.0, 0.5, 0.05)

st.sidebar.header("Tipo de salida")
tipo_salida = st.sidebar.radio(
    "Conexión de la espira",
    ["Anillos colectores (AC)", "Anillo partido (DC pulsante)"],
)
es_dc = tipo_salida.startswith("Anillo partido")

st.sidebar.header("Gráfica comparativa")
PARAM_VARIADO = st.sidebar.radio("Parámetro a variar", ["N", "B"], horizontal=True)
FACTOR = st.sidebar.number_input("Factor multiplicador", min_value=1.0, value=2.0, step=0.5)

st.sidebar.header("Medición experimental")
usar_medida = st.sidebar.checkbox("Tengo un valor medido con el multímetro")
fem_medida = None
tipo_medida = "Valor máximo (pico)"
if usar_medida:
    fem_medida = st.sidebar.number_input("fem medida [V]", min_value=0.0, value=0.45,
                                         step=0.01, format="%.4f")
    tipo_medida = st.sidebar.selectbox(
        "¿Qué magnitud midió el multímetro?",
        ["Valor máximo (pico)", "Promedio (multímetro en DC)", "RMS (multímetro en AC)"],
    )

# Cálculos
omega = 2 * np.pi * f
t = np.linspace(0, T_total, 2000)

def fem(t, N, B, A, omega):
    """fem inducida instantánea (Faraday-Lenz)."""
    return N * B * A * omega * np.sin(omega * t)

def fem_max(N, B, A, omega):
    return N * B * A * omega

casos = []
for k in (1, FACTOR):
    Nk = N * k if PARAM_VARIADO == "N" else N
    Bk = B * k if PARAM_VARIADO == "B" else B
    etiqueta = (f"N = {Nk:g} vueltas" if PARAM_VARIADO == "N" else f"B = {Bk:.2f} T")
    casos.append((Nk, Bk, etiqueta))

# Gráfica
fig, axs = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True)
for ax, (Nk, Bk, etiqueta), color in zip(axs, casos, ("tab:blue", "tab:red")):
    e = fem(t, Nk, Bk, A, omega)
    if es_dc:
        e = np.abs(e)  # el conmutador invierte la conexión cada semiciclo
    emax = fem_max(Nk, Bk, A, omega)
    ax.plot(t, e, color=color, lw=2, label=etiqueta)
    ax.axhline(emax, color="gray", ls="--", lw=1,
               label=rf"$\epsilon_{{máx}}$ = {emax:.3f} V")
    if not es_dc:
        ax.axhline(-emax, color="gray", ls="--", lw=1)
    ax.set_title(f"fem inducida ({etiqueta})")
    ax.set_xlabel("Tiempo [s]")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper right")
axs[0].set_ylabel("Voltaje [V]")
formula_tex = (r"$\epsilon(t)=NBA\omega\,|\sin(\omega t)|$" if es_dc
               else r"$\epsilon(t)=NBA\omega\,\sin(\omega t)$")
fig.suptitle(rf"Generador: {formula_tex}   "
             rf"(A={A * 1e4:.1f} cm², f={f} Hz)")
fig.tight_layout()

if es_dc:
    st.latex(r"\epsilon(t) = N\,B\,A\,\omega\,|\sin(\omega t)|")
else:
    st.latex(r"\epsilon(t) = N\,B\,A\,\omega\,\sin(\omega t)")

st.pyplot(fig)

buf = io.BytesIO()
fig.savefig(buf, format="png", dpi=200)
st.download_button("⬇️ Descargar gráfica (PNG)", data=buf.getvalue(),
                   file_name="grafica_voltaje_vs_tiempo.png", mime="image/png")
plt.close(fig)

# Teoría vs experimento
st.subheader("Teoría vs. experimento")
teo = fem_max(N, B, A, omega)
prom = (2 / np.pi) * teo if es_dc else 0.0   # promedio de |sin| = 2/π; de sin = 0
rms = teo / np.sqrt(2)                        # igual para sin y |sin|

c1, c2, c3, c4 = st.columns(4)
c1.metric("ω = 2πf", f"{omega:.2f} rad/s")
c2.metric("fem máxima (pico)", f"{teo:.4f} V")
c3.metric("Promedio (DC)", f"{prom:.4f} V")
c4.metric("Valor RMS", f"{rms:.4f} V")

st.subheader("Comparación con la medición")
if fem_medida is not None:
    referencia = {
        "Valor máximo (pico)": teo,
        "Promedio (multímetro en DC)": prom,
        "RMS (multímetro en AC)": rms,
    }[tipo_medida]
    if referencia == 0:
        st.warning("Con anillos colectores el promedio teórico es 0 V. "
                   "Para comparar, usa el valor pico o RMS (multímetro en AC).")
    else:
        err = abs(referencia - fem_medida) / referencia * 100
        e1, e2 = st.columns(2)
        e1.metric(f"Teórico ({tipo_medida})", f"{referencia:.4f} V")
        e2.metric("Error relativo", f"{err:.1f} %",
                  delta=f"{fem_medida - referencia:+.4f} V vs. teórico",
                  delta_color="off")
else:
    st.info("Activa la casilla de medición en la barra lateral para calcular el error.")
