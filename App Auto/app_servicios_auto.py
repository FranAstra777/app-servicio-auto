import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk  # pip install pillow

# ==== RUTAS DE IMÁGENES (AJUSTA A TUS ARCHIVOS) ====
LOGO_PATH = r"C:\Users\DELL\Desktop\App Auto\logoauto.jpg"
FONDO_PATH = r"C:\Users\DELL\Desktop\App Auto\fondoempresa.jpg"


class AppServiciosAuto:
    def __init__(self, root):
        self.root = root
        self.root.title("Servicios Automotrices")
        self.root.geometry("1000x600")

        # Datos actuales del cliente/auto
        self.cliente_actual = {}
        # Lista de servicios registrados
        self.registros_servicios = []

        # Cargar imágenes
        self.cargar_imagenes()

        # Estilos
        self.configurar_estilos()

        # Crear interfaz
        self.crear_widgets()

    # ================== IMÁGENES ==================
    def cargar_imagenes(self):
        # Logo
        try:
            img_logo = Image.open(LOGO_PATH)
            img_logo = img_logo.resize((220, 120), Image.LANCZOS)
            self.logo_img = ImageTk.PhotoImage(img_logo)
        except Exception as e:
            print("No se pudo cargar el logo:", e)
            self.logo_img = None

        # Fondo para servicios
        try:
            img_fondo = Image.open(FONDO_PATH)
            img_fondo = img_fondo.resize((800, 450), Image.LANCZOS)
            self.fondo_img = ImageTk.PhotoImage(img_fondo)
        except Exception as e:
            print("No se pudo cargar el fondo:", e)
            self.fondo_img = None

    # ================== ESTILOS ==================
    def configurar_estilos(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#f4f7fb")
        style.configure("Titulo.TLabel", font=("Segoe UI", 18, "bold"), background="#f4f7fb")
        style.configure("Subtitulo.TLabel", font=("Segoe UI", 12, "bold"), background="#f4f7fb")
        style.configure("TLabel", background="#f4f7fb", font=("Segoe UI", 10))
        style.configure("TButton", padding=6, font=("Segoe UI", 10))

    # ================== INTERFAZ ==================
    def crear_widgets(self):
        # Notebook de pestañas
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Pestaña Inicio / Datos
        self.tab_inicio = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_inicio, text="Datos del cliente")

        # Pestañas de servicios
        self.tab_aceite = self.crear_pestana_servicio("Cambio de aceite")
        self.tab_alineacion = self.crear_pestana_servicio("Alineación y balanceo")
        self.tab_afinacion = self.crear_pestana_servicio("Afinación")
        self.tab_frenos = self.crear_pestana_servicio("Frenos")
        self.tab_llantas = self.crear_pestana_servicio("Llantas")
        self.tab_susp_dir = self.crear_pestana_servicio("Suspensión y dirección")

        # Pestaña resumen
        self.tab_resumen = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_resumen, text="Resumen de autos")

        self.crear_contenido_inicio()
        self.crear_contenido_resumen()

    # ---------- pestaña de servicio genérica ----------
    def crear_pestana_servicio(self, nombre_servicio):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text=nombre_servicio)

        # Contenedor principal de la pestaña
        fondo_frame = tk.Frame(tab)
        fondo_frame.pack(fill="both", expand=True)

        # Si se pudo cargar la imagen, la ponemos como fondo
        if self.fondo_img:
            lbl_fondo = tk.Label(fondo_frame, image=self.fondo_img)
            lbl_fondo.place(x=0, y=0, relwidth=1, relheight=1)

        # Capa superior (color sólido, sin transparencia)
        overlay = tk.Frame(fondo_frame, bg="#111111")
        overlay.pack(fill="both", expand=True, padx=40, pady=30)

        lbl_titulo = tk.Label(
            overlay, text=nombre_servicio.upper(),
            font=("Segoe UI", 18, "bold"),
            bg="#111111", fg="white"
        )
        lbl_titulo.pack(anchor="w", pady=(0, 10))

        # label con info del cliente (se actualiza después)
        lbl_info_cliente = tk.Label(
            overlay,
            text="No hay cliente cargado.\nVe a la pestaña 'Datos del cliente' y guarda la información.",
            justify="left",
            font=("Segoe UI", 11),
            bg="#111111", fg="white"
        )
        lbl_info_cliente.pack(anchor="w", pady=10)

        # guardamos referencia en el propio tab para poder actualizarlo
        tab.lbl_info_cliente = lbl_info_cliente

        btn_confirmar = tk.Button(
            overlay,
            text=f"Confirmar servicio: {nombre_servicio}",
            font=("Segoe UI", 11, "bold"),
            bg="#ffcc00",
            activebackground="#e6b800",
            command=lambda s=nombre_servicio: self.confirmar_servicio(s)
        )
        btn_confirmar.pack(anchor="w", pady=20)

        return tab

    # ---------- contenido de pestaña inicio ----------
    def crear_contenido_inicio(self):
        frame_izq = ttk.Frame(self.tab_inicio)
        frame_izq.pack(side="left", fill="y", padx=20, pady=20)

        if self.logo_img:
            lbl_logo = ttk.Label(frame_izq, image=self.logo_img)
            lbl_logo.pack(pady=(0, 20))

        lbl_titulo = ttk.Label(frame_izq, text="SERVICIOS COMPLETOS", style="Titulo.TLabel")
        lbl_titulo.pack(anchor="w")

        lbl_desc = ttk.Label(
            frame_izq,
            text="Registra los datos del cliente y su vehículo,\n"
                 "luego selecciona el servicio en las pestañas de arriba.",
            wraplength=260
        )
        lbl_desc.pack(anchor="w", pady=10)

        # Formulario a la derecha
        frame_der = ttk.Frame(self.tab_inicio)
        frame_der.pack(side="left", fill="both", expand=True, padx=20, pady=20)

        ttk.Label(frame_der, text="Datos del cliente", style="Subtitulo.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 5)
        )

        # Cliente
        ttk.Label(frame_der, text="Nombre:").grid(row=1, column=0, sticky="e", pady=2)
        ttk.Label(frame_der, text="Apellido:").grid(row=2, column=0, sticky="e", pady=2)
        ttk.Label(frame_der, text="Correo:").grid(row=3, column=0, sticky="e", pady=2)
        ttk.Label(frame_der, text="Celular:").grid(row=4, column=0, sticky="e", pady=2)

        self.var_nombre = tk.StringVar()
        self.var_apellido = tk.StringVar()
        self.var_correo = tk.StringVar()
        self.var_celular = tk.StringVar()

        ttk.Entry(frame_der, textvariable=self.var_nombre, width=35).grid(row=1, column=1, pady=2, sticky="w")
        ttk.Entry(frame_der, textvariable=self.var_apellido, width=35).grid(row=2, column=1, pady=2, sticky="w")
        ttk.Entry(frame_der, textvariable=self.var_correo, width=35).grid(row=3, column=1, pady=2, sticky="w")
        ttk.Entry(frame_der, textvariable=self.var_celular, width=35).grid(row=4, column=1, pady=2, sticky="w")

        ttk.Label(frame_der, text="Datos del vehículo", style="Subtitulo.TLabel").grid(
            row=5, column=0, columnspan=2, sticky="w", pady=(15, 5)
        )

        ttk.Label(frame_der, text="Número de serie:").grid(row=6, column=0, sticky="e", pady=2)
        ttk.Label(frame_der, text="Marca:").grid(row=7, column=0, sticky="e", pady=2)
        ttk.Label(frame_der, text="Modelo:").grid(row=8, column=0, sticky="e", pady=2)
        ttk.Label(frame_der, text="Año:").grid(row=9, column=0, sticky="e", pady=2)

        self.var_serie = tk.StringVar()
        self.var_marca = tk.StringVar()
        self.var_modelo = tk.StringVar()
        self.var_anio = tk.StringVar()

        ttk.Entry(frame_der, textvariable=self.var_serie, width=35).grid(row=6, column=1, pady=2, sticky="w")
        ttk.Entry(frame_der, textvariable=self.var_marca, width=35).grid(row=7, column=1, pady=2, sticky="w")
        ttk.Entry(frame_der, textvariable=self.var_modelo, width=35).grid(row=8, column=1, pady=2, sticky="w")
        ttk.Entry(frame_der, textvariable=self.var_anio, width=35).grid(row=9, column=1, pady=2, sticky="w")

        btn_guardar = ttk.Button(frame_der, text="Guardar datos del cliente", command=self.guardar_datos_cliente)
        btn_guardar.grid(row=10, column=0, columnspan=2, pady=(15, 0))

    # ---------- contenido pestaña resumen ----------
    def crear_contenido_resumen(self):
        frame = ttk.Frame(self.tab_resumen)
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ttk.Label(frame, text="Autos en servicio", style="Subtitulo.TLabel").pack(anchor="w", pady=(0, 5))

        columnas = ("cliente", "servicio", "marca", "modelo", "anio")
        self.tree = ttk.Treeview(frame, columns=columnas, show="headings", height=15)
        self.tree.pack(fill="both", expand=True)

        self.tree.heading("cliente", text="Cliente")
        self.tree.heading("servicio", text="Servicio")
        self.tree.heading("marca", text="Marca")
        self.tree.heading("modelo", text="Modelo")
        self.tree.heading("anio", text="Año")

        self.tree.column("cliente", width=180)
        self.tree.column("servicio", width=150)
        self.tree.column("marca", width=100)
        self.tree.column("modelo", width=100)
        self.tree.column("anio", width=60)

        self.lbl_total_autos = ttk.Label(frame, text="Total de autos: 0")
        self.lbl_total_autos.pack(anchor="w", pady=10)

    # ================== LÓGICA ==================
    def guardar_datos_cliente(self):
        nombre = self.var_nombre.get().strip()
        apellido = self.var_apellido.get().strip()
        correo = self.var_correo.get().strip()
        celular = self.var_celular.get().strip()
        serie = self.var_serie.get().strip()
        marca = self.var_marca.get().strip()
        modelo = self.var_modelo.get().strip()
        anio = self.var_anio.get().strip()

        if not (nombre and apellido and serie and marca and modelo and anio):
            messagebox.showwarning(
                "Datos incompletos",
                "Por favor completa al menos nombre, apellido, serie, marca, modelo y año."
            )
            return

        self.cliente_actual = {
            "nombre": nombre,
            "apellido": apellido,
            "correo": correo,
            "celular": celular,
            "serie": serie,
            "marca": marca,
            "modelo": modelo,
            "anio": anio,
        }

        messagebox.showinfo("Datos guardados", "Datos del cliente y vehículo guardados correctamente.")

        info = (
            f"Cliente: {nombre} {apellido}\n"
            f"Correo: {correo}\n"
            f"Celular: {celular}\n\n"
            f"Vehículo: {marca} {modelo} ({anio})\n"
            f"Número de serie: {serie}"
        )

        # Actualizar texto en todas las pestañas de servicio
        for tab in [self.tab_aceite, self.tab_alineacion, self.tab_afinacion,
                    self.tab_frenos, self.tab_llantas, self.tab_susp_dir]:
            if hasattr(tab, "lbl_info_cliente"):
                tab.lbl_info_cliente.config(text=info)

    def confirmar_servicio(self, nombre_servicio):
        if not self.cliente_actual:
            messagebox.showwarning(
                "Sin datos",
                "Primero guarda los datos del cliente en la pestaña 'Datos del cliente'."
            )
            return

        registro = {
            "cliente": f"{self.cliente_actual['nombre']} {self.cliente_actual['apellido']}",
            "servicio": nombre_servicio,
            "marca": self.cliente_actual["marca"],
            "modelo": self.cliente_actual["modelo"],
            "anio": self.cliente_actual["anio"],
        }
        self.registros_servicios.append(registro)

        # Agregar a la tabla
        self.tree.insert(
            "", "end",
            values=(registro["cliente"], registro["servicio"],
                    registro["marca"], registro["modelo"], registro["anio"])
        )
        self.lbl_total_autos.config(text=f"Total de autos: {len(self.registros_servicios)}")

        messagebox.showinfo("Servicio registrado", f"Se registró el servicio: {nombre_servicio}")


if __name__ == "__main__":
    root = tk.Tk()
    app = AppServiciosAuto(root)
    root.mainloop()
