import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import multiprocessing as mp
from multiprocessing import Manager
from multiprocessing.managers import BaseManager
import time
from logica.CalculadoraEstadistica import proceso_trabajo, CacheLRU
import matplotlib.pyplot as plt
import matplotlib.backends.backend_tkagg as tkagg
from matplotlib.figure import Figure
import numpy as np

class VentanaPrincipal:
    def __init__(self):
        
        self.root = tk.Tk()
        self.root.title("Análisis Estadístico 📊")
        self.root.geometry("1000x700")
        self.root.resizable(True, True)
        self.root.minsize(900, 600)
        self.root.configure(bg="#f5f5f5")

        # Variables para almacenar frames
        self.frame_datos_uni = None
        self.frame_datos_bi = None
        self.canvas = None
        self.scrollbar = None
        self.entries_univariado = []
        self.entries_bivariado_x = []
        self.entries_bivariado_y = []
        self.entries_bivariado_z = []
        self.var_incluir_z = tk.BooleanVar(value=False)
        self.datos_univariado_actual = []
        self.datos_bivariado_x_actual = []
        self.datos_bivariado_y_actual = []
        
        # Variables para cálculos univariados
        self.var_media = tk.BooleanVar()
        self.var_mediana = tk.BooleanVar()
        self.var_moda = tk.BooleanVar()
        self.var_varianza = tk.BooleanVar()
        self.var_desviacion = tk.BooleanVar()
        self.var_rango = tk.BooleanVar()
        self.var_des_media = tk.BooleanVar()
        self.var_quartiles = tk.BooleanVar()
        self.var_percentiles = tk.BooleanVar()
        self.var_coef_var = tk.BooleanVar()
        self.var_sesgo = tk.BooleanVar()
        self.var_curtosis = tk.BooleanVar()
        self.var_outliers = tk.BooleanVar()
        self.var_min_max = tk.BooleanVar()
        
        # Variables para cálculos bivariados
        self.var_correlacion = tk.BooleanVar()
        self.var_regresion = tk.BooleanVar()
        self.var_r_cuadrado = tk.BooleanVar()
        self.var_covarianza = tk.BooleanVar()
        self.var_error_estandar = tk.BooleanVar()
        self.var_spearman = tk.BooleanVar()
        
        self.crear_widgets()

    def crear_widgets(self):
        # Limpiar ventana completamente primero
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Frame principal con fondo
        main_frame = tk.Frame(self.root, bg="#f5f5f5")
        main_frame.pack(fill="both", expand=True)
        
        # Header con degradado simulado (usando dos frames de colores)
        header = tk.Frame(main_frame, bg="#2c3e50", height=120)
        header.pack(fill="x", padx=0, pady=0)
        header.pack_propagate(False)
        
        # Título principal
        lbl_titulo = tk.Label(
            header,
            text="📊 ANÁLISIS ESTADÍSTICO",
            font=("Arial", 24, "bold"),
            bg="#2c3e50",
            fg="white"
        )
        lbl_titulo.pack(pady=20)
        
        # Subtítulo
        lbl_sub = tk.Label(
            header,
            text="Herramienta Profesional de Análisis de Datos",
            font=("Arial", 11, "italic"),
            bg="#2c3e50",
            fg="#ecf0f1"
        )
        lbl_sub.pack(pady=5)
        
        # Contenedor de tarjetas CON SCROLL
        container_outer = tk.Frame(main_frame, bg="#f5f5f5")
        container_outer.pack(fill="both", expand=True, padx=0, pady=0)
        
        # Canvas y scrollbar
        canvas = tk.Canvas(container_outer, bg="#f5f5f5", highlightthickness=0)
        scrollbar = ttk.Scrollbar(container_outer, orient="vertical", command=canvas.yview)
        container = tk.Frame(canvas, bg="#f5f5f5")
        
        container.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=container, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True, padx=40, pady=40)
        scrollbar.pack(side="right", fill="y")
        
        # Permitir scroll con rueda del ratón
        canvas.bind("<MouseWheel>", self._on_mousewheel_main)
        canvas.bind("<Button-4>", self._on_mousewheel_main)
        canvas.bind("<Button-5>", self._on_mousewheel_main)
        
        # Descripción general
        desc_frame = tk.Frame(container, bg="white", relief="flat", bd=1)
        desc_frame.pack(fill="x", pady=(0, 30))
        
        desc_label = tk.Label(
            desc_frame,
            text="🎯 Selecciona el tipo de análisis que necesitas:",
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#2c3e50"
        )
        desc_label.pack(padx=15, pady=15, anchor="w")
        
        # TARJETA UNIVARIADO
        card_uni = tk.Frame(container, bg="white", relief="flat", bd=1, highlightthickness=1, highlightbackground="#3498db")
        card_uni.pack(fill="x", pady=15)
        
        # Encabezado de tarjeta
        header_uni = tk.Frame(card_uni, bg="#3498db", height=60)
        header_uni.pack(fill="x", padx=0, pady=0)
        header_uni.pack_propagate(False)
        
        title_uni = tk.Label(
            header_uni,
            text="📈 ANÁLISIS UNIVARIADO",
            font=("Arial", 13, "bold"),
            bg="#3498db",
            fg="white"
        )
        title_uni.pack(pady=12)
        
        # Contenido de tarjeta
        content_uni = tk.Frame(card_uni, bg="white")
        content_uni.pack(fill="both", expand=True, padx=20, pady=15)
        
        desc_uni = tk.Label(
            content_uni,
            text="Analiza una sola variable. Calcula medidas de:\n"
                 "• Tendencia Central (media, mediana, moda)\n"
                 "• Dispersión (varianza, desviación estándar)\n"
                 "• Posición (cuartiles, percentiles)\n"
                 "• Forma (asimetría, curtosis, outliers)",
            font=("Arial", 10),
            bg="white",
            fg="#34495e",
            justify="left",
            wraplength=600
        )
        desc_uni.pack(anchor="w", pady=10)
        
        btn_univariado = tk.Button(
            content_uni,
            text="🚀 Iniciar Análisis Univariado",
            font=("Arial", 11, "bold"),
            bg="#3498db",
            fg="white",
            command=self.abrir_univariado,
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2"
        )
        btn_univariado.pack(anchor="e", pady=10)
        
        # TARJETA BIVARIADO
        card_bi = tk.Frame(container, bg="white", relief="flat", bd=1, highlightthickness=1, highlightbackground="#e74c3c")
        card_bi.pack(fill="x", pady=15)
        
        # Encabezado de tarjeta
        header_bi = tk.Frame(card_bi, bg="#e74c3c", height=60)
        header_bi.pack(fill="x", padx=0, pady=0)
        header_bi.pack_propagate(False)
        
        title_bi = tk.Label(
            header_bi,
            text="📊 ANÁLISIS BIVARIADO / TRIVARIADO",
            font=("Arial", 13, "bold"),
            bg="#e74c3c",
            fg="white"
        )
        title_bi.pack(pady=12)
        
        # Contenido de tarjeta
        content_bi = tk.Frame(card_bi, bg="white")
        content_bi.pack(fill="both", expand=True, padx=20, pady=15)
        
        desc_bi = tk.Label(
            content_bi,
            text="Analiza la relación entre dos o más variables. Calcula:\n"
                 "• Correlación de Pearson y Spearman\n"
                 "• Regresión lineal (ecuación de la recta)\n"
                 "• Coeficiente de determinación (R²)\n"
                 "• Covarianza y error estándar",
            font=("Arial", 10),
            bg="white",
            fg="#34495e",
            justify="left",
            wraplength=600
        )
        desc_bi.pack(anchor="w", pady=10)
        
        btn_bivariado = tk.Button(
            content_bi,
            text="🚀 Iniciar Análisis Bivariado/Trivariado",
            font=("Arial", 11, "bold"),
            bg="#e74c3c",
            fg="white",
            command=self.abrir_bivariado,
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2"
        )
        btn_bivariado.pack(anchor="e", pady=10)
        
        # Footer
        footer = tk.Frame(main_frame, bg="#34495e", height=50)
        footer.pack(fill="x", padx=0, pady=0, side="bottom")
        footer.pack_propagate(False)
        
        footer_label = tk.Label(
            footer,
            text="💡 Selecciona una opción arriba para comenzar tu análisis",
            font=("Arial", 10, "italic"),
            bg="#34495e",
            fg="#bdc3c7"
        )
        footer_label.pack(pady=15)

    def abrir_univariado(self):
        self.limpiar_ventana_completa()

        # Frame superior con título
        frame_header = tk.Frame(self.root, bg="#3498db", height=70)
        frame_header.pack(fill="x", padx=0, pady=0)
        frame_header.pack_propagate(False)
        
        lbl_titulo = tk.Label(
            frame_header,
            text="📈 ANÁLISIS UNIVARIADO",
            font=("Arial", 16, "bold"),
            bg="#3498db",
            fg="white"
        )
        lbl_titulo.pack(pady=15)

        # Canvas con scrollbar para TODO el contenido
        canvas_principal = tk.Canvas(self.root, bg="#f5f5f5", highlightthickness=0)
        scrollbar_principal = ttk.Scrollbar(self.root, orient="vertical", command=canvas_principal.yview)
        frame_contenedor = tk.Frame(canvas_principal, bg="#f5f5f5")
        
        frame_contenedor.bind(
            "<Configure>",
            lambda e: canvas_principal.configure(scrollregion=canvas_principal.bbox("all"))
        )
        
        canvas_principal.create_window((0, 0), window=frame_contenedor, anchor="nw")
        canvas_principal.configure(yscrollcommand=scrollbar_principal.set)
        
        # Permitir scroll con rueda del ratón
        canvas_principal.bind("<MouseWheel>", lambda e: self._scroll_content(canvas_principal, e))
        canvas_principal.bind("<Button-4>", lambda e: self._scroll_content(canvas_principal, e))
        canvas_principal.bind("<Button-5>", lambda e: self._scroll_content(canvas_principal, e))
        
        canvas_principal.pack(side="left", fill="both", expand=True)
        scrollbar_principal.pack(side="right", fill="y")

        # Frame principal con controles (dentro del canvas scrollable)
        frame_principal = tk.Frame(frame_contenedor, bg="#f5f5f5")
        frame_principal.pack(padx=20, pady=15, fill="x")

        # Cantidad de datos
        lbl_cantidad = tk.Label(
            frame_principal,
            text="Cantidad de datos:",
            font=("Arial", 10),
            bg="#f5f5f5"
        )
        lbl_cantidad.pack(side="left", padx=5)
        
        self.spin_cantidad = tk.Spinbox(
            frame_principal,
            from_=1,
            to=30,
            width=8,
            font=("Arial", 10),
            justify="center"
        )
        self.spin_cantidad.pack(side="left", padx=5)

        btn_generar = tk.Button(
            frame_principal,
            text="Generar campos",
            font=("Arial", 10),
            bg="#27ae60",
            fg="white",
            command=self.generar_campos_univariado,
            relief="flat",
            cursor="hand2"
        )
        btn_generar.pack(side="left", padx=10)

        # Marco para datos CON SCROLL
        frame_datos_contenedor = tk.Frame(frame_contenedor, bg="#ffffff", relief="flat", bd=1, height=300)
        frame_datos_contenedor.pack(padx=20, pady=10, fill="both", expand=True)
        frame_datos_contenedor.pack_propagate(False)

        # Etiqueta de datos
        lbl_datos = tk.Label(
            frame_datos_contenedor,
            text="Datos",
            font=("Arial", 10, "bold"),
            bg="#ecf0f1",
            fg="#2c3e50"
        )
        lbl_datos.pack(fill="x", padx=10, pady=5)

        # Canvas y Scrollbar para los datos
        self.canvas = tk.Canvas(frame_datos_contenedor, bg="white", highlightthickness=0, height=280)
        self.scrollbar = ttk.Scrollbar(frame_datos_contenedor, orient="vertical", command=self.canvas.yview)
        self.frame_datos_uni = tk.Frame(self.canvas, bg="white")

        self.frame_datos_uni.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.frame_datos_uni, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        # Permitir scroll con rueda del ratón
        self.canvas.bind("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind("<Button-4>", self._on_mousewheel)
        self.canvas.bind("<Button-5>", self._on_mousewheel)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # Mensaje inicial
        lbl_info = tk.Label(
            self.frame_datos_uni,
            text="Ingresar datos",
            foreground="gray",
            bg="white"
        )
        lbl_info.pack(pady=20)

        # Marco de opciones
        frame_opciones = tk.Frame(frame_contenedor, bg="#ecf0f1", relief="flat")
        frame_opciones.pack(padx=20, pady=10, fill="x")

        # Título de opciones
        lbl_opciones = tk.Label(
            frame_opciones,
            text="Seleccione los cálculos a realizar",
            font=("Arial", 10, "bold"),
            bg="#34495e",
            fg="white"
        )
        lbl_opciones.pack(fill="x", padx=10, pady=5)

        # Tendencia central
        lbl_tendencia = tk.Label(frame_opciones, text="📊 Tendencia Central:", font=("Arial", 9, "bold"), bg="#ecf0f1")
        lbl_tendencia.pack(anchor="w", padx=15, pady=(8, 3))
        
        frame_tendencia = tk.Frame(frame_opciones, bg="#ecf0f1")
        frame_tendencia.pack(anchor="w", padx=25, pady=3)

        tk.Checkbutton(frame_tendencia, text="Media", variable=self.var_media, bg="#ecf0f1").pack(side="left", padx=5)
        tk.Checkbutton(frame_tendencia, text="Mediana", variable=self.var_mediana, bg="#ecf0f1").pack(side="left", padx=5)
        tk.Checkbutton(frame_tendencia, text="Moda", variable=self.var_moda, bg="#ecf0f1").pack(side="left", padx=5)

        # Dispersión
        lbl_dispersion = tk.Label(frame_opciones, text="📏 Dispersión:", font=("Arial", 9, "bold"), bg="#ecf0f1")
        lbl_dispersion.pack(anchor="w", padx=15, pady=(8, 3))
        
        frame_dispersion = tk.Frame(frame_opciones, bg="#ecf0f1")
        frame_dispersion.pack(anchor="w", padx=25, pady=3)

        tk.Checkbutton(frame_dispersion, text="Varianza", variable=self.var_varianza, bg="#ecf0f1").pack(side="left", padx=5)
        tk.Checkbutton(frame_dispersion, text="Desviación", variable=self.var_desviacion, bg="#ecf0f1").pack(side="left", padx=5)
        tk.Checkbutton(frame_dispersion, text="Rango", variable=self.var_rango, bg="#ecf0f1").pack(side="left", padx=5)
        tk.Checkbutton(frame_dispersion, text="Des. Media", variable=self.var_des_media, bg="#ecf0f1").pack(side="left", padx=5)

        # Posición
        lbl_posicion = tk.Label(frame_opciones, text="📍 Posición:", font=("Arial", 9, "bold"), bg="#ecf0f1")
        lbl_posicion.pack(anchor="w", padx=15, pady=(8, 3))
        
        frame_posicion = tk.Frame(frame_opciones, bg="#ecf0f1")
        frame_posicion.pack(anchor="w", padx=25, pady=3)

        tk.Checkbutton(frame_posicion, text="Cuartiles", variable=self.var_quartiles, bg="#ecf0f1").pack(side="left", padx=5)
        tk.Checkbutton(frame_posicion, text="Percentiles", variable=self.var_percentiles, bg="#ecf0f1").pack(side="left", padx=5)
        tk.Checkbutton(frame_posicion, text="Coef. Variación", variable=self.var_coef_var, bg="#ecf0f1").pack(side="left", padx=5)

        # Forma
        lbl_forma = tk.Label(frame_opciones, text="🔷 Forma:", font=("Arial", 9, "bold"), bg="#ecf0f1")
        lbl_forma.pack(anchor="w", padx=15, pady=(8, 3))
        
        frame_forma = tk.Frame(frame_opciones, bg="#ecf0f1")
        frame_forma.pack(anchor="w", padx=25, pady=(3, 10))

        tk.Checkbutton(frame_forma, text="Asimetría", variable=self.var_sesgo, bg="#ecf0f1").pack(side="left", padx=5)
        tk.Checkbutton(frame_forma, text="Curtosis", variable=self.var_curtosis, bg="#ecf0f1").pack(side="left", padx=5)
        tk.Checkbutton(frame_forma, text="Outliers", variable=self.var_outliers, bg="#ecf0f1").pack(side="left", padx=5)
        tk.Checkbutton(frame_forma, text="Min/Max", variable=self.var_min_max, bg="#ecf0f1").pack(side="left", padx=5)

        # Botones inferiores
        frame_botones = tk.Frame(frame_contenedor, bg="#f5f5f5")
        frame_botones.pack(pady=15, fill="x")

        btn_calcular = tk.Button(
            frame_botones,
            text="🧮 Calcular",
            font=("Arial", 10, "bold"),
            bg="#27ae60",
            fg="white",
            command=self.calcular_univariado,
            relief="flat",
            padx=20,
            cursor="hand2"
        )
        btn_calcular.pack(side="left", padx=20)

        btn_volver = tk.Button(
            frame_botones,
            text="◀ Volver",
            font=("Arial", 10, "bold"),
            bg="#95a5a6",
            fg="white",
            command=self.volver_menu,
            relief="flat",
            padx=20,
            cursor="hand2"
        )
        btn_volver.pack(side="left", padx=10)
    
    def generar_campos_univariado(self):
        # Limpiar solo los datos
        for widget in self.frame_datos_uni.winfo_children():
            widget.destroy()

        try:
            cantidad = int(self.spin_cantidad.get())
        except ValueError:
            cantidad = 5
        
        self.entries_univariado = []

        for i in range(cantidad):
            tk.Label(
                self.frame_datos_uni,
                text=f"Dato {i+1}:",
                bg="white"
            ).grid(row=i, column=0, padx=10, pady=5, sticky="e")

            entry = ttk.Entry(self.frame_datos_uni, width=15)
            entry.grid(row=i, column=1, padx=10, pady=5)

            self.entries_univariado.append(entry)

    def _on_mousewheel(self, event):
        if self.canvas:
            if event.num == 5 or event.delta < 0:
                self.canvas.yview_scroll(1, "units")
            elif event.num == 4 or event.delta > 0:
                self.canvas.yview_scroll(-1, "units")
    
    def _scroll_content(self, canvas, event):
        """Manejador de scroll para el canvas principal"""
        if event.num == 5 or event.delta < 0:
            canvas.yview_scroll(1, "units")
        elif event.num == 4 or event.delta > 0:
            canvas.yview_scroll(-1, "units")
    
    def _scroll_botones(self, canvas, event):
        """Manejador de scroll para el canvas de botones"""
        if event.num == 5 or event.delta < 0:
            canvas.yview_scroll(1, "units")
        elif event.num == 4 or event.delta > 0:
            canvas.yview_scroll(-1, "units")
    
    def _on_mousewheel_main(self, event):
        """Para el scroll del canvas principal"""
        if event.num == 5 or event.delta < 0:
            event.widget.yview_scroll(1, "units")
        elif event.num == 4 or event.delta > 0:
            event.widget.yview_scroll(-1, "units")
    
    def graficar_caja(self, datos, resultados):
        """Crea una gráfica de caja (boxplot) usando los cuartiles"""
        try:
            ventana_grafica = tk.Toplevel(self.root)
            ventana_grafica.title("Gráfica de Caja")
            ventana_grafica.geometry("600x400")
            
            fig = Figure(figsize=(6, 4), dpi=100)
            ax = fig.add_subplot(111)
            
            ax.boxplot(datos, vert=True)
            ax.set_title("Gráfica de Caja (Boxplot)", fontsize=14, fontweight='bold')
            ax.set_ylabel("Valores", fontsize=12)
            ax.grid(True, alpha=0.3)
            
            canvas = tkagg.FigureCanvasTkAgg(fig, master=ventana_grafica)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar gráfica de caja: {str(e)}")
    
    def graficar_histograma(self, datos):
        """Crea un histograma de la distribución de datos"""
        try:
            ventana_grafica = tk.Toplevel(self.root)
            ventana_grafica.title("Histograma")
            ventana_grafica.geometry("600x400")
            
            fig = Figure(figsize=(6, 4), dpi=100)
            ax = fig.add_subplot(111)
            
            n, bins, patches = ax.hist(datos, bins=10, color='#3498db', edgecolor='black', alpha=0.7)
            
            ax.set_title("Histograma de Frecuencias", fontsize=14, fontweight='bold')
            ax.set_xlabel("Valores", fontsize=12)
            ax.set_ylabel("Frecuencia", fontsize=12)
            ax.grid(True, alpha=0.3, axis='y')
            
            canvas = tkagg.FigureCanvasTkAgg(fig, master=ventana_grafica)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar histograma: {str(e)}")
    
    def graficar_distribucion(self, datos):
        """Crea una gráfica de distribución con curva de densidad"""
        try:
            ventana_grafica = tk.Toplevel(self.root)
            ventana_grafica.title("Distribución de Datos")
            ventana_grafica.geometry("600x400")
            
            fig = Figure(figsize=(6, 4), dpi=100)
            ax = fig.add_subplot(111)
            
            # Histograma
            ax.hist(datos, bins=10, color='#3498db', edgecolor='black', alpha=0.6, density=True, label='Datos')
            
            # Curva de densidad gaussiana (aproximación)
            media = np.mean(datos)
            desv = np.std(datos)
            x = np.linspace(min(datos), max(datos), 100)
            y = (1 / (desv * np.sqrt(2 * np.pi))) * np.exp(-0.5 * ((x - media) / desv) ** 2)
            ax.plot(x, y, 'r-', linewidth=2, label='Densidad Teórica')
            
            ax.set_title("Distribución de Datos con Curva Teórica", fontsize=14, fontweight='bold')
            ax.set_xlabel("Valores", fontsize=12)
            ax.set_ylabel("Densidad", fontsize=12)
            ax.legend()
            ax.grid(True, alpha=0.3)
            
            canvas = tkagg.FigureCanvasTkAgg(fig, master=ventana_grafica)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar gráfica de distribución: {str(e)}")
    
    def graficar_regresion(self, datos_x, datos_y, resultados):
        """Crea una gráfica de regresión lineal"""
        try:
            ventana_grafica = tk.Toplevel(self.root)
            ventana_grafica.title("Regresión Lineal")
            ventana_grafica.geometry("600x400")
            
            fig = Figure(figsize=(6, 4), dpi=100)
            ax = fig.add_subplot(111)
            
            # Puntos de datos
            ax.scatter(datos_x, datos_y, color='#3498db', s=60, alpha=0.6, label='Datos')
            
            # Extraer parámetros de regresión
            m, b = None, None
            for nombre, valor in resultados:
                if nombre == "regresion":
                    m = valor['pendiente']
                    b = valor['intercepto']
                    break
            
            if m is not None and b is not None:
                # Línea de regresión
                x_linea = np.array([min(datos_x), max(datos_x)])
                y_linea = m * x_linea + b
                ax.plot(x_linea, y_linea, 'r-', linewidth=2, label=f'y = {m:.4f}x + {b:.4f}')
            
            ax.set_title("Regresión Lineal", fontsize=14, fontweight='bold')
            ax.set_xlabel("Variable X", fontsize=12)
            ax.set_ylabel("Variable Y", fontsize=12)
            ax.legend()
            ax.grid(True, alpha=0.3)
            
            canvas = tkagg.FigureCanvasTkAgg(fig, master=ventana_grafica)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar gráfica de regresión: {str(e)}")
    
    def graficar_scatter(self, datos_x, datos_y):
        """Crea una gráfica de dispersión (scatter plot)"""
        try:
            ventana_grafica = tk.Toplevel(self.root)
            ventana_grafica.title("Gráfica de Dispersión")
            ventana_grafica.geometry("600x400")
            
            fig = Figure(figsize=(6, 4), dpi=100)
            ax = fig.add_subplot(111)
            
            # Puntos de datos
            ax.scatter(datos_x, datos_y, color='#3498db', s=100, alpha=0.6, edgecolors='black', linewidth=1)
            
            ax.set_title("Gráfica de Dispersión (X vs Y)", fontsize=14, fontweight='bold')
            ax.set_xlabel("Variable X", fontsize=12)
            ax.set_ylabel("Variable Y", fontsize=12)
            ax.grid(True, alpha=0.3)
            
            canvas = tkagg.FigureCanvasTkAgg(fig, master=ventana_grafica)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar gráfica de dispersión: {str(e)}")

    def actualizar_encabezados_bivariado(self):
        """Actualiza los encabezados cuando se selecciona/deselecciona Z"""
        # Limpiar y regenerar los campos si ya existen
        if self.entries_bivariado_x:
            self.generar_campos_bivariado()

    def abrir_bivariado(self):
        self.limpiar_ventana_completa()

        # Frame superior con título
        frame_header = tk.Frame(self.root, bg="#e74c3c", height=70)
        frame_header.pack(fill="x", padx=0, pady=0)
        frame_header.pack_propagate(False)
        
        lbl_titulo = tk.Label(
            frame_header,
            text="📊 ANÁLISIS BIVARIADO / TRIVARIADO",
            font=("Arial", 16, "bold"),
            bg="#e74c3c",
            fg="white"
        )
        lbl_titulo.pack(pady=15)

        # Frame principal con controles
        frame_principal = tk.Frame(self.root, bg="#f5f5f5")
        frame_principal.pack(padx=20, pady=15, fill="x")

        # Cantidad de pares
        lbl_cantidad = tk.Label(
            frame_principal,
            text="Cantidad de pares:",
            font=("Arial", 10),
            bg="#f5f5f5"
        )
        lbl_cantidad.pack(side="left", padx=5)

        self.spin_cantidad_bi = tk.Spinbox(
            frame_principal,
            from_=1,
            to=20,
            width=8,
            font=("Arial", 10),
            justify="center"
        )
        self.spin_cantidad_bi.pack(side="left", padx=5)

        # Checkbox para incluir Z
        chk_z = tk.Checkbutton(
            frame_principal,
            text="Incluir variable Z",
            variable=self.var_incluir_z,
            command=self.actualizar_encabezados_bivariado,
            font=("Arial", 10),
            bg="#f5f5f5"
        )
        chk_z.pack(side="left", padx=15)

        btn_generar = tk.Button(
            frame_principal,
            text="Generar campos",
            font=("Arial", 10),
            bg="#27ae60",
            fg="white",
            command=self.generar_campos_bivariado,
            relief="flat",
            cursor="hand2"
        )
        btn_generar.pack(side="left", padx=10)

        # Marco para datos CON SCROLL
        frame_datos_contenedor = tk.Frame(self.root, bg="#ffffff", relief="flat", bd=1, height=280)
        frame_datos_contenedor.pack(padx=20, pady=10, fill="both", expand=True)
        frame_datos_contenedor.pack_propagate(False)

        # Etiqueta de datos
        lbl_datos = tk.Label(
            frame_datos_contenedor,
            text="Datos",
            font=("Arial", 10, "bold"),
            bg="#ecf0f1",
            fg="#2c3e50"
        )
        lbl_datos.pack(fill="x", padx=10, pady=5)

        # Canvas y Scrollbar para los datos
        self.canvas = tk.Canvas(frame_datos_contenedor, bg="white", highlightthickness=0, height=260)
        self.scrollbar = ttk.Scrollbar(frame_datos_contenedor, orient="vertical", command=self.canvas.yview)
        self.frame_datos_bi = tk.Frame(self.canvas, bg="white")

        self.frame_datos_bi.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.frame_datos_bi, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        # Permitir scroll con rueda del ratón
        self.canvas.bind("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind("<Button-4>", self._on_mousewheel)
        self.canvas.bind("<Button-5>", self._on_mousewheel)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # mensaje inicial
        lbl_info = tk.Label(
            self.frame_datos_bi,
            text="Ingresar pares o ternas de datos",
            foreground="gray",
            bg="white",
            font=("Arial", 10, "italic")
        )
        lbl_info.pack(pady=20)

        # Marco de opciones
        frame_opciones = tk.Frame(self.root, bg="#ecf0f1", relief="flat")
        frame_opciones.pack(padx=20, pady=10, fill="x")

        # Título de opciones
        lbl_opciones = tk.Label(
            frame_opciones,
            text="Seleccione los cálculos a realizar",
            font=("Arial", 10, "bold"),
            bg="#34495e",
            fg="white"
        )
        lbl_opciones.pack(fill="x", padx=10, pady=5)

        frame_checks = tk.Frame(frame_opciones, bg="#ecf0f1")
        frame_checks.pack(anchor="w", padx=25, pady=8)

        tk.Checkbutton(
            frame_checks,
            text="Pearson",
            variable=self.var_correlacion,
            bg="#ecf0f1"
        ).pack(side="left", padx=10)

        tk.Checkbutton(
            frame_checks,
            text="Regresión",
            variable=self.var_regresion,
            bg="#ecf0f1"
        ).pack(side="left", padx=10)

        tk.Checkbutton(
            frame_checks,
            text="R²",
            variable=self.var_r_cuadrado,
            bg="#ecf0f1"
        ).pack(side="left", padx=10)

        tk.Checkbutton(
            frame_checks,
            text="Covarianza",
            variable=self.var_covarianza,
            bg="#ecf0f1"
        ).pack(side="left", padx=10)

        tk.Checkbutton(
            frame_checks,
            text="Error Estándar",
            variable=self.var_error_estandar,
            bg="#ecf0f1"
        ).pack(side="left", padx=10)

        tk.Checkbutton(
            frame_checks,
            text="Spearman",
            variable=self.var_spearman,
            bg="#ecf0f1"
        ).pack(side="left", padx=10)

        # Botones inferiores
        frame_botones = tk.Frame(self.root, bg="#f5f5f5")
        frame_botones.pack(pady=15, fill="x")

        btn_calcular = tk.Button(
            frame_botones,
            text="🧮 Calcular",
            font=("Arial", 10, "bold"),
            bg="#27ae60",
            fg="white",
            command=self.calcular_bivariado,
            relief="flat",
            padx=20,
            cursor="hand2"
        )
        btn_calcular.pack(side="left", padx=20)

        btn_volver = tk.Button(
            frame_botones,
            text="◀ Volver",
            font=("Arial", 10, "bold"),
            bg="#95a5a6",
            fg="white",
            command=self.volver_menu,
            relief="flat",
            padx=20,
            cursor="hand2"
        )
        btn_volver.pack(side="left", padx=10)

    def generar_campos_bivariado(self):
        # Limpiar solo los datos
        for widget in self.frame_datos_bi.winfo_children():
            widget.destroy()

        try:
            cantidad = int(self.spin_cantidad_bi.get())
        except ValueError:
            cantidad = 5
        
        self.entries_bivariado_x = []
        self.entries_bivariado_y = []
        self.entries_bivariado_z = []
        incluir_z = self.var_incluir_z.get()

        # Encabezados
        header_frame = tk.Frame(self.frame_datos_bi, bg="white")
        header_frame.pack(fill="x", padx=20, pady=5)
        
        tk.Label(header_frame, text="X", font=("Arial", 10, "bold"), bg="white").pack(side="left", padx=5)
        tk.Label(header_frame, text="Y", font=("Arial", 10, "bold"), bg="white").pack(side="left", padx=5)
        
        if incluir_z:
            tk.Label(header_frame, text="Z", font=("Arial", 10, "bold"), bg="white").pack(side="left", padx=5)

        for i in range(cantidad):
            # Etiqueta para el par/tripleta
            tk.Label(
                self.frame_datos_bi,
                text=f"Par {i+1}:" if not incluir_z else f"Dato {i+1}:",
                bg="white"
            ).pack(anchor="w", padx=5, pady=3)

            # Frame para X, Y, Z en la misma fila
            row_frame = tk.Frame(self.frame_datos_bi, bg="white")
            row_frame.pack(fill="x", padx=20, pady=2)

            # Entrada para X
            entry_x = ttk.Entry(row_frame, width=12)
            entry_x.pack(side="left", padx=5)
            self.entries_bivariado_x.append(entry_x)

            # Entrada para Y
            entry_y = ttk.Entry(row_frame, width=12)
            entry_y.pack(side="left", padx=5)
            self.entries_bivariado_y.append(entry_y)

            # Entrada para Z (si está habilitado)
            if incluir_z:
                entry_z = ttk.Entry(row_frame, width=12)
                entry_z.pack(side="left", padx=5)
                self.entries_bivariado_z.append(entry_z)

    def volver_menu(self):
        self.crear_widgets()

    def limpiar_ventana_completa(self):
        # Limpiar toda la ventana
        for widget in self.root.winfo_children():
            widget.destroy()

    def limpiar_ventana(self):
        # Método para limpiar solo los frames de datos (si existen)
        if self.frame_datos_uni:
            for widget in self.frame_datos_uni.winfo_children():
                widget.destroy()
        if self.frame_datos_bi:
            for widget in self.frame_datos_bi.winfo_children():
                widget.destroy()

    def mostrar(self):
        self.root.mainloop()
    def calcular_univariado(self):
        try:
            datos = [float(e.get()) for e in self.entries_univariado]
            self.datos_univariado_actual = datos
        except ValueError:
            messagebox.showerror("Error", "Ingrese solo números")
            return

        operaciones = []

        # Tendencia central
        if self.var_media.get():
            operaciones.append("media")
        if self.var_mediana.get():
            operaciones.append("mediana")
        if self.var_moda.get():
            operaciones.append("moda")

        # Dispersión
        if self.var_varianza.get():
            operaciones.append("varianza")
        if self.var_desviacion.get():
            operaciones.append("desviacion")
        if self.var_rango.get():
            operaciones.append("rango")
        if self.var_des_media.get():
            operaciones.append("des_media")

        # Posición
        if self.var_quartiles.get():
            operaciones.append("quartiles")
        if self.var_percentiles.get():
            operaciones.append("percentiles")
        if self.var_coef_var.get():
            operaciones.append("coef_variacion")

        # Forma
        if self.var_sesgo.get():
            operaciones.append("sesgo")
        if self.var_curtosis.get():
            operaciones.append("curtosis")
        if self.var_outliers.get():
            operaciones.append("outliers")
        if self.var_min_max.get():
            operaciones.append("min_max")

        if not operaciones:
            messagebox.showwarning("Aviso", "Seleccione al menos una operación")
            return

        # =============================
        # MULTIPROCESSING + CACHÉ
        # =============================
        cache_manager = BaseManager()
        cache_manager.register('CacheLRU', CacheLRU)
        cache_manager.start()
        cache = cache_manager.CacheLRU(capacidad=10)

        sync_manager = Manager()
        lock = sync_manager.Lock()

        inicio = time.time()

        with mp.Pool(mp.cpu_count()) as pool:
            args = [(op, datos, cache, lock) for op in operaciones]
            resultados = pool.starmap(proceso_trabajo, args)

        fin = time.time()

        cache_manager.shutdown()

        # Si la muestra tiene exactamente 30 datos, solicitar mu0 y calcular prueba t y CI 90%
        if len(datos) == 30:
            mu0 = simpledialog.askfloat(
                "Prueba t de Student",
                "Ingrese el valor de μ₀ (media poblacional a probar):",
                parent=self.root
            )
            if mu0 is not None:
                n = 30
                media = float(np.mean(datos))
                s = float(np.std(datos, ddof=1))
                # estadístico t (dos colas)
                t_stat = 0.0
                if s > 0:
                    t_stat = (media - mu0) / (s / np.sqrt(n))
                t_crit = 1.699
                decision = "Rechazar H0" if abs(t_stat) > t_crit else "No rechazar H0"
                resultados.append(("t_test", {"mu0": float(mu0), "t_stat": float(t_stat), "t_crit": float(t_crit), "decision": decision}))
                # Intervalo de confianza 90%
                li = media - t_crit * s / np.sqrt(n)
                ls = media + t_crit * s / np.sqrt(n)
                resultados.append(("ci90", {"li": float(li), "ls": float(ls)}))

        self.mostrar_resultados(resultados, fin - inicio, datos_originales=datos)
    def mostrar_resultados(self, resultados, tiempo, datos_originales=None, datos_y=None):
       ventana = tk.Toplevel(self.root)
       ventana.title("Resultados y Gráficas")
       ventana.geometry("800x600")

       # Frame principal dividido en dos partes
       frame_principal = tk.Frame(ventana)
       frame_principal.pack(fill="both", expand=True)

       # Área IZQUIERDA para resultados (70%)
       frame_resultado_area = tk.Frame(frame_principal)
       frame_resultado_area.pack(side="left", fill="both", expand=True, padx=10, pady=10)

       lbl_titulo_resultado = tk.Label(
           frame_resultado_area,
           text="📋 Resultados Estadísticos",
           font=("Arial", 11, "bold"),
           bg="white"
       )
       lbl_titulo_resultado.pack(fill="x", padx=5, pady=5)

       texto = tk.Text(frame_resultado_area, wrap="word", font=("Arial", 9))
       texto.pack(fill="both", expand=True)

       texto.insert("end", "RESULTADOS\n")
       texto.insert("end", "="*40 + "\n\n")

       for nombre, valor in resultados:
           # Formateo especial para prueba t
           if nombre == "t_test" and isinstance(valor, dict):
               texto.insert("end", f"📊 PRUEBA t DE STUDENT:\n")
               texto.insert("end", f"  • μ₀: {valor.get('mu0'):.4f}\n")
               texto.insert("end", f"  • Estadístico t: {valor.get('t_stat'):.4f}\n")
               texto.insert("end", f"  • Valor crítico (t 90%): {valor.get('t_crit'):.3f}\n")
               texto.insert("end", f"  • Resultado: {valor.get('decision')}\n\n")
               continue

           # Formateo especial para intervalo de confianza 90%
           if nombre == "ci90" and isinstance(valor, dict):
               li = valor.get('li')
               ls = valor.get('ls')
               texto.insert("end", f"📊 INTERVALO DE CONFIANZA 90%:\n")
               texto.insert("end", f"  • Límite inferior (LI): {li:.4f}\n")
               texto.insert("end", f"  • Límite superior (LS): {ls:.4f}\n")
               texto.insert("end", f"\nCon un nivel de confianza del 90%, se estima que la media poblacional del tiempo de ejecución se encuentra entre {li:.4f} ms y {ls:.4f} ms.\n\n")
               continue

           if isinstance(valor, dict):
               texto.insert("end", f"📊 {nombre.upper()}:\n")
               for k, v in valor.items():
                   if isinstance(v, float):
                       texto.insert("end", f"  • {k}: {v:.4f}\n")
                   elif isinstance(v, list):
                       texto.insert("end", f"  • {k}: {v}\n")
                   else:
                       texto.insert("end", f"  • {k}: {v}\n")
               texto.insert("end", "\n")
           elif isinstance(valor, float):
               texto.insert("end", f"📊 {nombre.upper()}: {valor:.4f}\n")
           elif isinstance(valor, list):
               texto.insert("end", f"📊 {nombre.upper()}: {valor}\n")
           else:
               texto.insert("end", f"📊 {nombre.upper()}: {valor}\n")

       texto.insert("end", "\n" + "="*40 + "\n")
       texto.insert("end", f"⏱️  Tiempo total: {tiempo:.4f} segundos")
       texto.config(state="disabled")

       # Área DERECHA para gráficas (30%)
       frame_graficas = tk.Frame(frame_principal, bg="#ecf0f1", relief="sunken", bd=2)
       frame_graficas.pack(side="right", fill="both", padx=10, pady=10, ipadx=5, ipady=5)

       lbl_graficas = tk.Label(
           frame_graficas,
           text="📊 Visualizaciones",
           font=("Arial", 11, "bold"),
           bg="#ecf0f1",
           fg="#2c3e50"
       )
       lbl_graficas.pack(fill="x", padx=5, pady=5)

       # Canvas con scroll para los botones
       canvas_botones = tk.Canvas(frame_graficas, bg="#ecf0f1", highlightthickness=0, width=200)
       scrollbar_botones = ttk.Scrollbar(frame_graficas, orient="vertical", command=canvas_botones.yview)
       frame_botones_contenedor = tk.Frame(canvas_botones, bg="#ecf0f1")
       
       frame_botones_contenedor.bind(
           "<Configure>",
           lambda e: canvas_botones.configure(scrollregion=canvas_botones.bbox("all"))
       )
       
       canvas_botones.create_window((0, 0), window=frame_botones_contenedor, anchor="nw")
       canvas_botones.configure(yscrollcommand=scrollbar_botones.set)
       canvas_botones.bind("<MouseWheel>", lambda e: self._scroll_botones(canvas_botones, e))
       
       canvas_botones.pack(side="left", fill="both", expand=True)
       scrollbar_botones.pack(side="right", fill="y")

       # BOTONES DE GRÁFICAS UNIVARIADAS
       if datos_originales is not None and datos_y is None:
           btn_caja = tk.Button(
               frame_botones_contenedor,
               text="📦 Gráfica de\nCaja",
               font=("Arial", 8, "bold"),
               bg="#3498db",
               fg="white",
               command=lambda: self.graficar_caja(datos_originales, resultados),
               relief="flat",
               cursor="hand2",
               wraplength=100,
               padx=5,
               pady=8
           )
           btn_caja.pack(fill="x", pady=5, padx=5)

           btn_histograma = tk.Button(
               frame_botones_contenedor,
               text="📊 Histograma",
               font=("Arial", 8, "bold"),
               bg="#e74c3c",
               fg="white",
               command=lambda: self.graficar_histograma(datos_originales),
               relief="flat",
               cursor="hand2",
               padx=5,
               pady=8
           )
           btn_histograma.pack(fill="x", pady=5, padx=5)

           btn_distribucion = tk.Button(
               frame_botones_contenedor,
               text="📈 Distribución",
               font=("Arial", 8, "bold"),
               bg="#f39c12",
               fg="white",
               command=lambda: self.graficar_distribucion(datos_originales),
               relief="flat",
               cursor="hand2",
               padx=5,
               pady=8
           )
           btn_distribucion.pack(fill="x", pady=5, padx=5)

       # BOTONES DE GRÁFICAS BIVARIADAS
       elif datos_y is not None and datos_originales is not None:
           btn_regresion = tk.Button(
               frame_botones_contenedor,
               text="📉 Regresión\nLineal",
               font=("Arial", 8, "bold"),
               bg="#27ae60",
               fg="white",
               command=lambda: self.graficar_regresion(datos_originales, datos_y, resultados),
               relief="flat",
               cursor="hand2",
               wraplength=100,
               padx=5,
               pady=8
           )
           btn_regresion.pack(fill="x", pady=5, padx=5)

           btn_scatter = tk.Button(
               frame_botones_contenedor,
               text="🔵 Dispersión\n(X vs Y)",
               font=("Arial", 8, "bold"),
               bg="#9b59b6",
               fg="white",
               command=lambda: self.graficar_scatter(datos_originales, datos_y),
               relief="flat",
               cursor="hand2",
               wraplength=100,
               padx=5,
               pady=8
           )
           btn_scatter.pack(fill="x", pady=5, padx=5)

       sep = ttk.Separator(frame_botones_contenedor, orient="horizontal")
       sep.pack(fill="x", pady=10, padx=5)

       btn_cerrar = tk.Button(
           frame_botones_contenedor,
           text="❌ Cerrar",
           font=("Arial", 8, "bold"),
           bg="#95a5a6",
           fg="white",
           command=ventana.destroy,
           relief="flat",
           cursor="hand2",
           padx=5,
           pady=8
       )
       btn_cerrar.pack(fill="x", pady=5, padx=5)
    def calcular_bivariado(self):
       try:
           datos_x = [float(e.get()) for e in self.entries_bivariado_x]
           datos_y = [float(e.get()) for e in self.entries_bivariado_y]
           
           self.datos_bivariado_x_actual = datos_x
           self.datos_bivariado_y_actual = datos_y
           
           if self.var_incluir_z.get():
               datos_z = [float(e.get()) for e in self.entries_bivariado_z]
           else:
               datos_z = None
               
       except ValueError:
           messagebox.showerror("Error", "Ingrese solo números")
           return

       operaciones = []
       if self.var_correlacion.get():
           operaciones.append("correlacion")
       if self.var_regresion.get():
           operaciones.append("regresion")
       if self.var_r_cuadrado.get():
           operaciones.append("r_cuadrado")
       if self.var_covarianza.get():
           operaciones.append("covarianza")
       if self.var_error_estandar.get():
           operaciones.append("error_estandar")
       if self.var_spearman.get():
           operaciones.append("spearman")

       if not operaciones:
           messagebox.showwarning("Aviso", "Seleccione una operación")
           return

       cache_manager = BaseManager()
       cache_manager.register('CacheLRU', CacheLRU)
       cache_manager.start()
       cache = cache_manager.CacheLRU(capacidad=10)

       sync_manager = Manager()
       lock = sync_manager.Lock()

       inicio = time.time()

       with mp.Pool(mp.cpu_count()) as pool:
           if datos_z:
               args = [(op, datos_x, cache, lock, datos_y, datos_z) for op in operaciones]
           else:
               args = [(op, datos_x, cache, lock, datos_y) for op in operaciones]
           resultados = pool.starmap(proceso_trabajo, args)

       fin = time.time()

       cache_manager.shutdown()

       self.mostrar_resultados(resultados, fin - inicio, datos_originales=datos_x, datos_y=datos_y)


