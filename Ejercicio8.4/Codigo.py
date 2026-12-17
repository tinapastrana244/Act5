"""
Ejercicio 8.4 - Cuadros de diálogo (Nómina de empleados)
Libro: Ejercicios de Programación Orientada a Objetos con Java y UML (L. Bermón Angarita)

Aplicación con menú que permite:
  * Agregar empleados mediante un cuadro de diálogo (formulario).
  * Calcular la nómina y mostrarla en una tabla con el total mensual.
  * Guardar la nómina en un archivo de texto (Nómina.txt) en la carpeta elegida.
Se usan los cuadros de diálogo de tkinter: messagebox (información, error,
advertencia, confirmación) y filedialog (selección de carpeta).
"""
import os
import tkinter as tk
from enum import Enum
from tkinter import ttk, messagebox, filedialog


class TipoCargo(Enum):
    DIRECTIVO = "Directivo"
    ESTRATEGICO = "Estratégico"
    OPERATIVO = "Operativo"


class TipoGenero(Enum):
    MASCULINO = "Masculino"
    FEMENINO = "Femenino"


class Empleado:
    def __init__(self, nombre, apellidos, cargo, genero, salario_dia, dias_trabajados,
                 otros_ingresos, pagos_salud, aporte_pensiones):
        self.nombre = nombre
        self.apellidos = apellidos
        self.cargo = cargo
        self.genero = genero
        self.salario_dia = salario_dia
        self.dias_trabajados = dias_trabajados
        self.otros_ingresos = otros_ingresos
        self.pagos_salud = pagos_salud
        self.aporte_pensiones = aporte_pensiones

    def calcular_nomina(self):
        """Salario mensual = salario día × días + otros ingresos − salud − pensiones."""
        return (self.salario_dia * self.dias_trabajados + self.otros_ingresos
                - self.pagos_salud - self.aporte_pensiones)

    def a_texto(self):
        return (f"Nombre = {self.nombre}\n"
                f"Apellidos = {self.apellidos}\n"
                f"Cargo = {self.cargo.value}\n"
                f"Género = {self.genero.value}\n"
                f"Salario por día = ${self.salario_dia:,.2f}\n"
                f"Días trabajados = {self.dias_trabajados}\n"
                f"Otros ingresos = ${self.otros_ingresos:,.2f}\n"
                f"Pagos salud = ${self.pagos_salud:,.2f}\n"
                f"Aportes pensiones = ${self.aporte_pensiones:,.2f}\n"
                f"Salario mensual = ${self.calcular_nomina():,.2f}\n")


class ListaEmpleados:
    def __init__(self):
        self.lista = []

    def agregar_empleado(self, empleado):
        self.lista.append(empleado)

    def total_nomina(self):
        return sum(e.calcular_nomina() for e in self.lista)

    def a_texto(self):
        separador = "-" * 40 + "\n"
        texto = separador.join(e.a_texto() for e in self.lista)
        return texto + separador + f"Total nómina = ${self.total_nomina():,.2f}\n"

    def guardar(self, carpeta, nombre_archivo="Nómina.txt"):
        ruta = os.path.join(carpeta, nombre_archivo)
        with open(ruta, "w", encoding="utf-8") as archivo:
            archivo.write(self.a_texto())
        return ruta


class DialogoAgregarEmpleado(tk.Toplevel):
    """Cuadro de diálogo modal con el formulario de un empleado."""

    def __init__(self, padre, lista):
        super().__init__(padre)
        self.lista = lista
        self.title("Agregar Empleado")
        self.resizable(False, False)
        self.transient(padre)
        self._crear_componentes()
        self.grab_set()

    def _crear_componentes(self):
        f = tk.Frame(self, padx=15, pady=15)
        f.grid()
        self.entradas = {}

        def campo(fila, texto, clave):
            tk.Label(f, text=texto).grid(row=fila, column=0, sticky="w", pady=3)
            e = tk.Entry(f, width=24)
            e.grid(row=fila, column=1, sticky="w", pady=3, padx=(10, 0))
            self.entradas[clave] = e

        campo(0, "Nombre:", "nombre")
        campo(1, "Apellidos:", "apellidos")

        tk.Label(f, text="Cargo:").grid(row=2, column=0, sticky="w", pady=3)
        self.cargo = ttk.Combobox(f, values=[c.value for c in TipoCargo], state="readonly", width=21)
        self.cargo.current(0)
        self.cargo.grid(row=2, column=1, sticky="w", pady=3, padx=(10, 0))

        tk.Label(f, text="Género:").grid(row=3, column=0, sticky="w", pady=3)
        self.genero = tk.StringVar(value=TipoGenero.MASCULINO.value)
        gen = tk.Frame(f)
        gen.grid(row=3, column=1, sticky="w", padx=(10, 0))
        for i, g in enumerate(TipoGenero):
            tk.Radiobutton(gen, text=g.value, value=g.value, variable=self.genero).grid(row=0, column=i, padx=(0, 10))

        campo(4, "Salario por día:", "salario")
        tk.Label(f, text="Días trabajados al mes:").grid(row=5, column=0, sticky="w", pady=3)
        self.var_dias = tk.IntVar(value=30)
        self.dias = tk.Spinbox(f, from_=1, to=31, width=5, textvariable=self.var_dias)
        self.dias.grid(row=5, column=1, sticky="w", pady=3, padx=(10, 0))
        campo(6, "Otros ingresos:", "otros")
        campo(7, "Pagos por salud:", "salud")
        campo(8, "Aportes pensiones:", "pensiones")

        botones = tk.Frame(f)
        botones.grid(row=9, column=0, columnspan=2, pady=(12, 0))
        tk.Button(botones, text="Agregar", width=10, command=self.agregar).grid(row=0, column=0, padx=5)
        tk.Button(botones, text="Borrar", width=10, command=self.limpiar).grid(row=0, column=1, padx=5)

    def llenar(self, **datos):
        """Útil para pruebas: llena el formulario con los datos dados."""
        for clave, valor in datos.items():
            if clave in self.entradas:
                self.entradas[clave].delete(0, tk.END)
                self.entradas[clave].insert(0, str(valor))
        if "cargo" in datos:
            self.cargo.set(datos["cargo"])
        if "genero" in datos:
            self.genero.set(datos["genero"])
        if "dias" in datos:
            self.var_dias.set(datos["dias"])

    def limpiar(self):
        for e in self.entradas.values():
            e.delete(0, tk.END)
        self.cargo.current(0)
        self.genero.set(TipoGenero.MASCULINO.value)
        self.var_dias.set(30)

    def agregar(self):
        try:
            nombre = self.entradas["nombre"].get().strip()
            apellidos = self.entradas["apellidos"].get().strip()
            if not nombre or not apellidos:
                raise ValueError("campo vacío")
            empleado = Empleado(
                nombre, apellidos,
                TipoCargo(self.cargo.get()), TipoGenero(self.genero.get()),
                float(self.entradas["salario"].get()), int(self.dias.get()),
                float(self.entradas["otros"].get()), float(self.entradas["salud"].get()),
                float(self.entradas["pensiones"].get()))
        except ValueError:
            messagebox.showerror("Error", "Campo nulo o error en formato de número", parent=self)
            return
        self.lista.agregar_empleado(empleado)
        messagebox.showinfo("Mensaje", "El empleado ha sido agregado.", parent=self)
        self.limpiar()


class VentanaNomina(tk.Toplevel):
    def __init__(self, padre, lista):
        super().__init__(padre)
        self.title("Nómina de Empleados")
        self.resizable(False, False)
        f = tk.Frame(self, padx=15, pady=15)
        f.grid()
        tk.Label(f, text="Lista de empleados:").grid(row=0, column=0, sticky="w")
        columnas = ("nombre", "apellidos", "sueldo")
        tabla = ttk.Treeview(f, columns=columnas, show="headings", height=7)
        for col, ancho in zip(columnas, (120, 150, 130)):
            tabla.heading(col, text=col.upper())
            tabla.column(col, width=ancho, anchor="e" if col == "sueldo" else "w")
        for e in lista.lista:
            tabla.insert("", tk.END, values=(e.nombre, e.apellidos, f"$ {e.calcular_nomina():,.0f}"))
        tabla.grid(row=1, column=0, pady=5)
        tk.Label(f, text=f"Total nómina mensual = $ {lista.total_nomina():,.0f}",
                  font=("Arial", 10, "bold")).grid(row=2, column=0, sticky="e")


class VentanaPrincipal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Nómina")
        self.resizable(False, False)
        self.empleados = ListaEmpleados()
        self._crear_componentes()

    def _crear_componentes(self):
        barra = tk.Menu(self)
        menu = tk.Menu(barra, tearoff=0)
        menu.add_command(label="Agregar empleado", command=self.agregar_empleado)
        menu.add_command(label="Calcular nómina", command=self.calcular_nomina)
        menu.add_separator()
        menu.add_command(label="Guardar archivo", command=self.guardar_archivo)
        barra.add_cascade(label="Menú", menu=menu)
        self.config(menu=barra)

        f = tk.Frame(self, padx=20, pady=20)
        f.grid()
        tk.Label(f, text="Nómina de empleados", font=("Arial", 13, "bold")).grid(pady=(0, 12))
        for texto, accion in (("Agregar empleado", self.agregar_empleado),
                              ("Calcular nómina", self.calcular_nomina),
                              ("Guardar archivo", self.guardar_archivo)):
            tk.Button(f, text=texto, width=24, command=accion).grid(pady=4)
        self.estado = tk.Label(f, text="Empleados registrados: 0", fg="blue")
        self.estado.grid(pady=(10, 0))

    def _actualizar_estado(self):
        self.estado.config(text=f"Empleados registrados: {len(self.empleados.lista)}")

    def agregar_empleado(self):
        dialogo = DialogoAgregarEmpleado(self, self.empleados)
        dialogo.bind("<Destroy>", lambda _e: self._actualizar_estado(), add="+")
        return dialogo

    def calcular_nomina(self):
        if not self.empleados.lista:
            messagebox.showwarning("Advertencia", "No hay empleados registrados.", parent=self)
            return None
        return VentanaNomina(self, self.empleados)

    def guardar_archivo(self):
        if not self.empleados.lista:
            messagebox.showwarning("Advertencia", "No hay empleados para guardar.", parent=self)
            return
        carpeta = filedialog.askdirectory(parent=self, title="Seleccione la carpeta destino")
        if not carpeta:
            return
        try:
            self.empleados.guardar(carpeta)
        except OSError:
            messagebox.showerror("Error", "No se pudo crear el archivo.", parent=self)
            return
        messagebox.showinfo("Mensaje", f"El archivo Nómina.txt se ha creado en:\n{carpeta}", parent=self)


def main():
    VentanaPrincipal().mainloop()


if __name__ == "__main__":
    main()
