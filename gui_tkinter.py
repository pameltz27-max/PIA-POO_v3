import tkinter as tk
from tkinter import ttk, messagebox

from controlador import Controlador
from modelos import Libro


class GUITkinter:
    def __init__(self, ctrl: Controlador) -> None:
        self.ctrl = ctrl
        self.inicio = None

    # ================= UTILIDADES =================
    def _libro_a_tupla(self, libro: Libro):
        return (
            libro.id,
            libro.titulo,
            libro.autor,
            libro.genero,
            libro.isbn,
            libro.cantidad,
        )

    def _cargar_tabla(self, tree, libros):
        tree.delete(*tree.get_children())
        for libro in libros:
            tree.insert("", "end", values=self._libro_a_tupla(libro))

    def _crear_tabla(self, ventana):
        contenedor = tk.Frame(ventana)
        contenedor.pack(fill="both", expand=True, padx=15, pady=10)

        scroll_y = tk.Scrollbar(contenedor, orient="vertical")
        scroll_x = tk.Scrollbar(contenedor, orient="horizontal")

        tree = ttk.Treeview(
            contenedor,
            columns=("ID", "Titulo", "Autor", "Genero", "ISBN", "Cantidad"),
            show="headings",
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set,
            height=12
        )

        scroll_y.config(command=tree.yview)
        scroll_x.config(command=tree.xview)

        tree.heading("ID", text="ID")
        tree.heading("Titulo", text="Título")
        tree.heading("Autor", text="Autor")
        tree.heading("Genero", text="Género")
        tree.heading("ISBN", text="ISBN")
        tree.heading("Cantidad", text="Cantidad")

        tree.column("ID", width=60, anchor="center")
        tree.column("Titulo", width=200, anchor="w")
        tree.column("Autor", width=180, anchor="w")
        tree.column("Genero", width=140, anchor="w")
        tree.column("ISBN", width=150, anchor="w")
        tree.column("Cantidad", width=90, anchor="center")

        tree.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")

        contenedor.grid_rowconfigure(0, weight=1)
        contenedor.grid_columnconfigure(0, weight=1)

        self._cargar_tabla(tree, self.ctrl.listar_libros())
        return tree

    def _extraer_id_seleccion(self, tree):
        seleccion = tree.selection()
        if not seleccion:
            return None, None
        item = seleccion[0]
        valores = tree.item(item, "values")
        if not valores:
            return None, None
        return item, valores

    # ================= VENTANA AGREGAR =================
    def ventana_agregar(self):
        ventana = tk.Toplevel()
        ventana.title("Agregar Libro")
        ventana.geometry("470x330")
        ventana.resizable(False, False)

        labels = ["Título", "Autor", "Género", "ISBN", "Cantidad"]
        entradas = []

        for i, texto in enumerate(labels):
            tk.Label(ventana, text=texto).grid(row=i, column=0, padx=15, pady=12, sticky="e")
            entry = tk.Entry(ventana, width=32)
            entry.grid(row=i, column=1, padx=10, pady=12)
            entradas.append(entry)

        def guardar():
            titulo = entradas[0].get().strip()
            autor = entradas[1].get().strip()
            genero = entradas[2].get().strip()
            isbn = entradas[3].get().strip()
            cantidad_txt = entradas[4].get().strip()

            if not all([titulo, autor, genero, isbn, cantidad_txt]):
                messagebox.showwarning("Error", "Llena todos los campos")
                return

            try:
                cantidad = int(cantidad_txt)
            except ValueError:
                messagebox.showwarning("Error", "La cantidad debe ser un número entero")
                return

            try:
                nuevo_id = self.ctrl.agregar_libro(titulo, autor, genero, isbn, cantidad)
                if nuevo_id is None:
                    messagebox.showerror("Error", "No se pudo agregar el libro")
                    return
                messagebox.showinfo("Éxito", "Libro agregado")
                ventana.destroy()
            except PermissionError as e:
                messagebox.showerror("Permiso denegado", str(e))
            except Exception as e:
                messagebox.showerror("Error", str(e))

        tk.Button(
            ventana,
            text="Guardar",
            width=18,
            height=2,
            command=guardar
        ).grid(row=5, column=0, columnspan=2, pady=20)

    # ================= VENTANA BUSCAR =================
    def ventana_buscar(self, admin=False):
        ventana = tk.Toplevel()
        ventana.title("Buscar Libro")
        ventana.geometry("980x600")

        frame = tk.Frame(ventana)
        frame.pack(pady=10)

        mapa_criterios = {
            "Título": "titulo",
            "Autor": "autor",
            "Género": "genero",
            "ISBN": "isbn",
        }

        combo = ttk.Combobox(
            frame,
            values=list(mapa_criterios.keys()),
            state="readonly",
            width=15
        )
        combo.set("Título")
        combo.grid(row=0, column=0, padx=10)

        entry = tk.Entry(frame, width=35)
        entry.grid(row=0, column=1, padx=10)

        tree = self._crear_tabla(ventana)

        def buscar():
            texto = entry.get().strip()
            criterio = mapa_criterios[combo.get()]

            if texto == "":
                self._cargar_tabla(tree, self.ctrl.listar_libros())
                return

            encontrados = self.ctrl.buscar_libros(criterio, texto)
            self._cargar_tabla(tree, encontrados)

        def mostrar_todos():
            self._cargar_tabla(tree, self.ctrl.listar_libros())

        def editar():
            _, datos = self._extraer_id_seleccion(tree)

            if not datos:
                messagebox.showwarning("Error", "Selecciona un libro")
                return

            libro_id = int(datos[0])

            libro = self.ctrl.obtener_libro(libro_id)
            if libro is None:
                messagebox.showwarning("Error", "No se encontró el libro")
                return

            editar_win = tk.Toplevel(ventana)
            editar_win.title("Editar Libro")
            editar_win.geometry("470x330")
            editar_win.resizable(False, False)

            labels = ["Título", "Autor", "Género", "ISBN", "Cantidad"]
            entradas = []
            valores = [libro.titulo, libro.autor, libro.genero, libro.isbn, str(libro.cantidad)]

            for i, texto in enumerate(labels):
                tk.Label(editar_win, text=texto).grid(row=i, column=0, padx=15, pady=12, sticky="e")
                e = tk.Entry(editar_win, width=32)
                e.grid(row=i, column=1, padx=10, pady=12)
                e.insert(0, valores[i])
                entradas.append(e)

            def guardar():
                titulo = entradas[0].get().strip()
                autor = entradas[1].get().strip()
                genero = entradas[2].get().strip()
                isbn = entradas[3].get().strip()
                cantidad_txt = entradas[4].get().strip()

                if not all([titulo, autor, genero, isbn, cantidad_txt]):
                    messagebox.showwarning("Error", "Llena todos los campos")
                    return

                try:
                    cantidad = int(cantidad_txt)
                except ValueError:
                    messagebox.showwarning("Error", "La cantidad debe ser un número entero")
                    return

                try:
                    self.ctrl.editar_libro(libro_id, titulo, autor, genero, isbn, cantidad)
                    self._cargar_tabla(tree, self.ctrl.listar_libros())
                    editar_win.destroy()
                    messagebox.showinfo("Éxito", "Libro actualizado")
                except PermissionError as e:
                    messagebox.showerror("Permiso denegado", str(e))
                except Exception as e:
                    messagebox.showerror("Error", str(e))

            tk.Button(
                editar_win,
                text="Guardar Cambios",
                width=18,
                height=2,
                command=guardar
            ).grid(row=5, column=0, columnspan=2, pady=20)

        def eliminar():
            _, datos = self._extraer_id_seleccion(tree)

            if not datos:
                messagebox.showwarning("Error", "Selecciona un libro")
                return

            libro_id = int(datos[0])

            if messagebox.askyesno("Confirmar", "¿Eliminar libro?"):
                try:
                    self.ctrl.borrar_libro(libro_id)
                    self._cargar_tabla(tree, self.ctrl.listar_libros())
                    messagebox.showinfo("Éxito", "Libro eliminado")
                except PermissionError as e:
                    messagebox.showerror("Permiso denegado", str(e))
                except Exception as e:
                    messagebox.showerror("Error", str(e))

        botones = tk.Frame(ventana)
        botones.pack(pady=10)

        tk.Button(
            botones,
            text="Buscar",
            width=15,
            height=2,
            command=buscar
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            botones,
            text="Mostrar Todos",
            width=15,
            height=2,
            command=mostrar_todos
        ).grid(row=0, column=1, padx=5)

        if admin:
            tk.Button(
                botones,
                text="Editar",
                width=15,
                height=2,
                command=editar
            ).grid(row=0, column=2, padx=5)

            tk.Button(
                botones,
                text="Eliminar",
                width=15,
                height=2,
                command=eliminar
            ).grid(row=0, column=3, padx=5)

            columna = 4
        else:
            columna = 2

        tk.Button(
            botones,
            text="Cerrar",
            width=15,
            height=2,
            command=ventana.destroy
        ).grid(row=0, column=columna, padx=5)

    # ================= MENÚ ADMIN =================
    def menu_admin(self):
        root = tk.Tk()
        root.title("Menú Administrador")
        root.geometry("550x250")
        root.resizable(False, False)

        tk.Label(
            root,
            text="Sistema de Gestión de Libros",
            font=("Arial", 20, "bold")
        ).pack(pady=25)

        frame = tk.Frame(root)
        frame.pack(pady=20)

        def cerrar_sesion():
            self.ctrl.cerrar_sesion()
            root.destroy()
            self.iniciar()

        opciones = [
            ("Agregar", self.ventana_agregar),
            ("Buscar", lambda: self.ventana_buscar(True)),
            ("Cerrar Sesión", cerrar_sesion),
        ]

        for i, (texto, comando) in enumerate(opciones):
            tk.Button(
                frame,
                text=texto,
                width=18,
                height=2,
                command=comando
            ).grid(row=0, column=i, padx=10)

        root.mainloop()

    # ================= MENÚ CLIENTE =================
    def menu_cliente(self):
        ventana = tk.Tk()
        ventana.title("Cliente")
        ventana.geometry("400x220")
        ventana.resizable(False, False)

        tk.Label(
            ventana,
            text="Catálogo de Libros",
            font=("Arial", 18, "bold")
        ).pack(pady=25)

        tk.Button(
            ventana,
            text="Buscar",
            width=20,
            height=2,
            command=lambda: self.ventana_buscar(False)
        ).pack(pady=10)

        tk.Button(
            ventana,
            text="Salir",
            width=20,
            height=2,
            command=ventana.quit
        ).pack(pady=10)

        ventana.mainloop()

    # ================= LOGIN ADMIN =================
    def abrir_login_admin(self):
        self.inicio.destroy()

        login = tk.Tk()
        login.title("Inicio de Sesión")
        login.geometry("420x280")
        login.resizable(False, False)

        tk.Label(
            login,
            text="Iniciar Sesión",
            font=("Arial", 20, "bold")
        ).pack(pady=20)

        frame = tk.Frame(login)
        frame.pack(pady=10)

        tk.Label(frame, text="Usuario").grid(row=0, column=0, padx=10, pady=10)
        entry_usuario = tk.Entry(frame, width=25)
        entry_usuario.grid(row=0, column=1)

        tk.Label(frame, text="Contraseña").grid(row=1, column=0, padx=10, pady=10)
        entry_password = tk.Entry(frame, width=25, show="*")
        entry_password.grid(row=1, column=1)

        def validar():
            usuario = entry_usuario.get().strip()
            password = entry_password.get().strip()

            if self.ctrl.iniciar_sesion(usuario, password):
                login.destroy()
                self.menu_admin()
            else:
                messagebox.showerror("Error", "Usuario o contraseña incorrectos")

        tk.Button(
            login,
            text="Ingresar",
            width=20,
            height=2,
            command=validar
        ).pack(pady=20)

        login.mainloop()

    # ================= INICIO =================
    def iniciar(self):
        self.inicio = tk.Tk()
        self.inicio.title("Sistema de Libros")
        self.inicio.geometry("420x280")
        self.inicio.resizable(False, False)

        tk.Label(
            self.inicio,
            text="Sistema de Libros",
            font=("Arial", 20, "bold")
        ).pack(pady=30)

        tk.Button(
            self.inicio,
            text="Ingresar como Admin",
            width=22,
            height=2,
            command=self.abrir_login_admin
        ).pack(pady=10)

        tk.Button(
            self.inicio,
            text="Entrar como Cliente",
            width=22,
            height=2,
            command=lambda: [self.inicio.destroy(), self.menu_cliente()]
        ).pack(pady=10)

        self.inicio.mainloop()