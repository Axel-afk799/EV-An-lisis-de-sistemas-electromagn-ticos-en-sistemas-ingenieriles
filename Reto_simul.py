import numpy as np
import matplotlib.pyplot as plt

# parametros
N = 50             # número de vueltas
A = 0.03 * 0.04    # área de la espira (m^2) (ej. 3 cm x 4 cm)
B = 0.15           # campo magnético (T)
f = 10.0           # frecuencia de rotación (Hz)  (10 Hz = 600 RPM)

# valor medido en tu prueba con el multímetro (pon None si aún no lo tienes)
fem_medida = None  # (V), ej. 0.45

# para la gráfica comparativa: se grafica el prototipo (x1) y el mismo prototipo con el parámetro elegido multiplicado por FACTOR
PARAM_VARIADO = "N" # N o B
FACTOR = 2

T_total = 0.5       # tiempo simulado (s)
# fin de parametros

omega = 2 * np.pi * f
t = np.linspace(0, T_total, 2000)

def fem(t, N, B, A, omega):
    """fem inducida instantánea (Faraday-Lenz)."""
    return N * B * A * omega * np.sin(omega * t)

def fem_max(N, B, A, omega):
    return N * B * A * omega

# casos a comparar, derivados del mismo conjunto de parámetros
casos = []
for k in (1, FACTOR):
    Nk = N * k if PARAM_VARIADO == "N" else N
    Bk = B * k if PARAM_VARIADO == "B" else B
    etiqueta = (f"N = {Nk} vueltas" if PARAM_VARIADO == "N"
                else f"B = {Bk:.2f} T")
    casos.append((Nk, Bk, etiqueta))

# voltaje vs. tiempo 
fig, axs = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True)
for ax, (Nk, Bk, etiqueta), color in zip(axs, casos, ("tab:blue", "tab:red")):
    e = fem(t, Nk, Bk, A, omega)
    emax = fem_max(Nk, Bk, A, omega)
    ax.plot(t, e, color=color, lw=2, label=etiqueta)
    ax.axhline(emax, color="gray", ls="--", lw=1,
               label=rf"$\epsilon_{{máx}}$ = {emax:.3f} V")
    ax.axhline(-emax, color="gray", ls="--", lw=1)
    ax.set_title(f"fem inducida ({etiqueta})")
    ax.set_xlabel("Tiempo [s]")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper right")
axs[0].set_ylabel("Voltaje [V]")
fig.suptitle(rf"Generador: $\epsilon(t)=NBA\omega\,\sin(\omega t)$   "
             rf"(A={A*1e4:.1f} cm², f={f} Hz)")
fig.tight_layout()
fig.savefig("grafica_voltaje_vs_tiempo.png", dpi=200)

# teoría vs experimento 
teo = fem_max(N, B, A, omega)
print("=" * 55)
print(f"ω = 2πf = {omega:.2f} rad/s")
print(f"fem máxima teórica (prototipo): {teo:.4f} V")
if fem_medida is not None:
    err = abs(teo - fem_medida) / teo * 100
    print(f"fem medida: {fem_medida:.4f} V  |  error relativo: {err:.1f} %")
else:
    print("Aún no hay valor medido: escribe 'fem_medida' para calcular el error.")
print("=" * 55)

plt.show()