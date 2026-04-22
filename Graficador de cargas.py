import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
from tkinter import ttk

K = 8.99e9  # Constante de Coulomb



# FUNCIÓN QUE GENERA LA SIMULACIÓN

def simular():
    cargas = []
    for i in range(num_cargas.get()):
        try:
            x = float(entries[i][0].get())
            y = float(entries[i][1].get())
            q_micro = float(entries[i][2].get())
            signo = entries[i][3].get()
        except:
            continue

        if signo == "-":
            q_micro = -abs(q_micro)
        else:
            q_micro = abs(q_micro)

        q = q_micro * 1e-6
        cargas.append((x, y, q, q_micro))

    # Si no hay cargas válidas, salir
    if len(cargas) == 0:
        return

    # ---------------------------------------
    # Auto-ajustar límites del gráfico
    # ---------------------------------------
    xs = [c[0] for c in cargas]
    ys = [c[1] for c in cargas]

    xmin = min(xs) - 3
    xmax = max(xs) + 3
    ymin = min(ys) - 3
    ymax = max(ys) + 3

    # ---------------------------------------
    # Crear malla adaptativa
    # ---------------------------------------
    X = np.linspace(xmin, xmax, 300)
    Y = np.linspace(ymin, ymax, 300)
    X, Y = np.meshgrid(X, Y)

    Ex = np.zeros(X.shape)
    Ey = np.zeros(Y.shape)

    # ---------------------------------------
    # Cálculo del campo total
    # ---------------------------------------
    for (Xq, Yq, q, _) in cargas:
        dx = X - Xq
        dy = Y - Yq
        r2 = dx**2 + dy**2
        r2[r2 == 0] = 1e-12
        r = np.sqrt(r2)

        Ex += K * q * dx / (r2 * r)
        Ey += K * q * dy / (r2 * r)

    # ---------------------------------------
    # Dibujar campo en la figura
    # ---------------------------------------
    fig.clear()
    ax = fig.add_subplot(111)

    magnitud = np.log(np.hypot(Ex, Ey))
    ax.streamplot(X, Y, Ex, Ey, color=magnitud, cmap='inferno')

    # ---------------------------------------
    # Dibujar cargas + etiquetas mejoradas
    # ---------------------------------------
    for i, (Xq, Yq, q, q_micro) in enumerate(cargas, start=1):
        size = np.clip(abs(q_micro) * 0.8, 10, 40)

        # punto
        if q > 0:
            ax.plot(Xq, Yq, 'ro', markersize=size)
        else:
            ax.plot(Xq, Yq, 'bo', markersize=size)

        # desplazamiento automático
        offset = 0.35 + 0.10 * (i % 3)

        ax.text(Xq + offset, Yq + offset,
                f"Carga {i}\n{q_micro:.1f} μC",
                fontsize=9,
                bbox=dict(facecolor='white', alpha=0.7))

    ax.set_title("Campo eléctrico generado por cargas puntuales")
    ax.set_xlabel("x [m]")
    ax.set_ylabel("y [m]")
    ax.grid(True)
    ax.set_aspect('equal')

    # aplicar límites automáticos
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)

    canvas.draw()



# ---------------------------------------
# ACTUALIZAR CAMPOS CUANDO SE CAMBIA # DE CARGAS
# ---------------------------------------
def actualizar_campos(*args):
    for frame in carga_frames:
        frame.destroy()
    carga_frames.clear()
    entries.clear()

    for i in range(num_cargas.get()):
        frame = ttk.LabelFrame(root, text=f"Carga {i+1}")
        frame.grid(row=2+i, column=0, padx=10, pady=5, sticky="w")

        ttk.Label(frame, text="x:").grid(row=0, column=0)
        e_x = ttk.Entry(frame, width=6)
        e_x.grid(row=0, column=1)

        ttk.Label(frame, text="y:").grid(row=0, column=2)
        e_y = ttk.Entry(frame, width=6)
        e_y.grid(row=0, column=3)

        ttk.Label(frame, text="Magnitud (μC):").grid(row=1, column=0)
        e_q = ttk.Entry(frame, width=6)
        e_q.grid(row=1, column=1)

        ttk.Label(frame, text="Signo:").grid(row=1, column=2)
        signo_box = ttk.Combobox(frame, values=["+", "-"], width=3)
        signo_box.current(0)
        signo_box.grid(row=1, column=3)

        entries.append((e_x, e_y, e_q, signo_box))
        carga_frames.append(frame)



# ---------------------------------------
# INTERFAZ GRÁFICA PRINCIPAL
# ---------------------------------------
root = tk.Tk()
root.title("Simulador de Campo Eléctrico")

ttk.Label(root, text="Simulador interactivo de cargas puntuales", font=("Arial", 14)).grid(row=0, column=0, pady=10)

# Número de cargas
num_cargas = tk.IntVar(value=2)
ttk.Label(root, text="Número de cargas:").grid(row=1, column=0, sticky="w", padx=10)
spin = ttk.Spinbox(root, from_=1, to=10, textvariable=num_cargas, width=5)
spin.grid(row=1, column=0, sticky="e", padx=10)
num_cargas.trace_add("write", actualizar_campos)

entries = []
carga_frames = []

actualizar_campos()

# Botón Simular
boton = ttk.Button(root, text="Simular Campo", command=simular)
boton.grid(row=20, column=0, pady=10)

# Figura matplotlib
fig = plt.Figure(figsize=(6, 6))
canvas = FigureCanvasTkAgg(fig, master=root)
canvas.get_tk_widget().grid(row=0, column=1, rowspan=30, padx=10, pady=10)

root.mainloop()