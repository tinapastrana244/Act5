"""
Ejercicio 8.5 - Gestión de contenidos (Hotel)
Libro: Ejercicios de Programación Orientada a Objetos con Java y UML (L. Bermón Angarita)

Un hotel tiene 10 habitaciones: las 1 a 5 cuestan $120.000 por día y las 6 a 10
cuestan $160.000 por día. La aplicación permite:
  * Consultar las habitaciones (disponible / no disponible) y reservar una.
  * Registrar el ingreso de un huésped (fecha, nombre, apellidos, documento).
  * Registrar la salida: calcula los días de alojamiento y el total a pagar.
Se usan varios gestores de geometría (grid y pack) y ventanas secundarias.
"""
import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox, simpledialog

FORMATO_FECHA = "%Y-%m-%d"


class Huesped:
    def __init__(self, nombres, apellidos, documento_identidad):
        self.nombres = nombres
        self.apellidos = apellidos
        self.documento_identidad = documento_identidad
        self.fecha_ingreso = None
        self.fecha_salida = None

    def dias_alojamiento(self):
        return (self.fecha_salida - self.fecha_ingreso).days


class Habitacion:
    def __init__(self, numero, precio_dia):
        self.numero = numero
        self.precio_dia = precio_dia
        self.disponible = True
        self.huesped = None

    def ocupar(self, huesped):
        self.huesped = huesped
        self.disponible = False

    def liberar(self):
        self.huesped = None
        self.disponible = True


class Hotel:
    def __init__(self):
        self.habitaciones = [Habitacion(n, 120000 if n <= 5 else 160000) for n in range(1, 11)]

    def buscar_habitacion(self, numero):
        for habitacion in self.habitaciones:
            if habitacion.numero == numero:
                return habitacion
        return None

    def esta_ocupada(self, numero):
        habitacion = self.buscar_habitacion(numero)
        return habitacion is not None and not habitacion.disponible

    def registrar_ingreso(self, numero, huesped, fecha):
        huesped.fecha_ingreso = fecha
        self.buscar_habitacion(numero).ocupar(huesped)

    def calcular_pago(self, numero, fecha_salida):
        """Devuelve (días, total). Lanza ValueError si la fecha de salida no es posterior."""
        habitacion = self.buscar_habitacion(numero)
        huesped = habitacion.huesped
        if fecha_salida <= huesped.fecha_ingreso:
            raise ValueError("La fecha de salida debe ser mayor que la de ingreso.")
        huesped.fecha_salida = fecha_salida
        dias = huesped.dias_alojamiento()
        return dias, dias * habitacion.precio_dia

    def registrar_salida(self, numero):
        self.buscar_habitacion(numero).liberar()


def pesos(valor):
    return "$ " + f"{valor:,.0f}".replace(",", ".")


def leer_fecha(texto):
    return datetime.strptime(texto.strip(), FORMATO_FECHA).date()


class VentanaHabitaciones(tk.Toplevel):
    def __init__(self, padre, hotel):
        super().__init__(padre)
        self.padre = padre
        self.hotel = hotel
        self.title("Habitaciones")
        self.resizable(False, False)
        self._crear_componentes()

    def _crear_componentes(self):
        tablero = tk.Frame(self, padx=15, pady=15)
        tablero.pack()
        for i, hab in enumerate(self.hotel.habitaciones):
            color = "#2e7d32" if hab.disponible else "#b00020"
            tarjeta = tk.Frame(tablero, highlightbackground=color, highlightthickness=2, padx=8, pady=6)
            tarjeta.grid(row=i // 5, column=i % 5, padx=5, pady=5)
            tk.Label(tarjeta, text=f"Habitación {hab.numero}", font=("Arial", 10, "bold")).pack()
            tk.Label(tarjeta, text="Disponible" if hab.disponible else "No disponible", fg=color).pack()
            tk.Label(tarjeta, text=pesos(hab.precio_dia) + "/día", fg="#555555").pack()

        reserva = tk.Frame(self, padx=15, pady=10)
        reserva.pack()
        tk.Label(reserva, text="Habitación a reservar:").pack(side="left")
        self.var_numero = tk.IntVar(value=1)
        self.numero = tk.Spinbox(reserva, from_=1, to=10, width=4, textvariable=self.var_numero)
        self.numero.pack(side="left", padx=8)
        tk.Button(reserva, text="Aceptar", command=self.aceptar).pack(side="left", padx=8)

    def aceptar(self):
        numero = int(self.numero.get())
        if self.hotel.esta_ocupada(numero):
            messagebox.showinfo("Mensaje", "La habitación está ocupada", parent=self)
            return None
        self.destroy()
        return VentanaIngreso(self.padre, self.hotel, numero)


class VentanaIngreso(tk.Toplevel):
    def __init__(self, padre, hotel, numero):
        super().__init__(padre)
        self.hotel = hotel
        self.numero = numero
        self.title("Ingreso")
        self.resizable(False, False)
        self._crear_componentes()

    def _crear_componentes(self):
        f = tk.Frame(self, padx=15, pady=15)
        f.grid()
        tk.Label(f, text=f"Habitación: {self.numero}", font=("Arial", 11, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w")
        self.campos = {}
        filas = (("fecha", "Fecha (aaaa-mm-dd):"), ("nombre", "Nombre:"),
                 ("apellidos", "Apellidos:"), ("documento", "Doc. identidad:"))
        for i, (clave, texto) in enumerate(filas, start=1):
            tk.Label(f, text=texto).grid(row=i, column=0, sticky="w", pady=3)
            e = tk.Entry(f, width=22)
            e.grid(row=i, column=1, pady=3, padx=(10, 0))
            self.campos[clave] = e
        self.campos["fecha"].insert(0, datetime.now().strftime(FORMATO_FECHA))
        botones = tk.Frame(f)
        botones.grid(row=5, column=0, columnspan=2, pady=(10, 0))
        tk.Button(botones, text="Aceptar", command=self.registrar).grid(row=0, column=0, padx=5)
        tk.Button(botones, text="Cancelar", command=self.destroy).grid(row=0, column=1, padx=5)

    def registrar(self):
        datos = {c: e.get().strip() for c, e in self.campos.items()}
        if "" in datos.values():
            messagebox.showwarning("Mensaje", "Todos los campos son obligatorios.", parent=self)
            return
        try:
            fecha = leer_fecha(datos["fecha"])
        except ValueError:
            messagebox.showerror("Mensaje", "La fecha no está en el formato solicitado", parent=self)
            return
        if not datos["documento"].isdigit():
            messagebox.showerror("Error", "Campo nulo o error en formato de número", parent=self)
            return
        huesped = Huesped(datos["nombre"], datos["apellidos"], int(datos["documento"]))
        self.hotel.registrar_ingreso(self.numero, huesped, fecha)
        messagebox.showinfo("Mensaje", "El huésped ha sido registrado", parent=self)
        self.destroy()


class VentanaSalida(tk.Toplevel):
    def __init__(self, padre, hotel, numero):
        super().__init__(padre)
        self.hotel = hotel
        self.numero = numero
        self.title("Salida huéspedes")
        self.resizable(False, False)
        self._crear_componentes()

    def _crear_componentes(self):
        hab = self.hotel.buscar_habitacion(self.numero)
        h = hab.huesped
        f = tk.Frame(self, padx=15, pady=15)
        f.grid()
        tk.Label(f, text=f"Habitación: {self.numero}", font=("Arial", 11, "bold")).grid(sticky="w")
        tk.Label(f, text=f"Huésped: {h.nombres} {h.apellidos} (CC {h.documento_identidad})").grid(sticky="w")
        tk.Label(f, text=f"Fecha de ingreso: {h.fecha_ingreso.strftime(FORMATO_FECHA)}").grid(sticky="w", pady=(0, 8))
        tk.Label(f, text="Fecha de salida (aaaa-mm-dd):").grid(sticky="w")
        self.fecha_salida = tk.Entry(f, width=30)
        self.fecha_salida.grid(sticky="ew", pady=3)
        tk.Button(f, text="Calcular", command=self.calcular).grid(sticky="ew", pady=3)
        self.lbl_dias = tk.Label(f, text="Cantidad de días: ")
        self.lbl_dias.grid(sticky="w")
        self.lbl_total = tk.Label(f, text="Total: ", font=("Arial", 10, "bold"))
        self.lbl_total.grid(sticky="w")
        self.b_registrar = tk.Button(f, text="Registrar salida", state="disabled", command=self.registrar)
        self.b_registrar.grid(sticky="ew", pady=(8, 0))

    def calcular(self):
        self.b_registrar.config(state="disabled")
        try:
            dias, total = self.hotel.calcular_pago(self.numero, leer_fecha(self.fecha_salida.get()))
        except ValueError as error:
            mensaje = str(error) if "salida" in str(error) else "La fecha no está en el formato solicitado"
            messagebox.showerror("Mensaje", mensaje, parent=self)
            return
        self.lbl_dias.config(text=f"Cantidad de días: {dias}")
        self.lbl_total.config(text=f"Total: {pesos(total)}")
        self.b_registrar.config(state="normal")

    def registrar(self):
        self.hotel.registrar_salida(self.numero)
        messagebox.showinfo("Mensaje", "Se ha registrado la salida del huésped.", parent=self)
        self.destroy()


class VentanaPrincipal(tk.Tk):
    def __init__(self, hotel=None):
        super().__init__()
        self.hotel = hotel or Hotel()
        self.title("Hotel")
        self.resizable(False, False)
        self._crear_componentes()

    def _crear_componentes(self):
        barra = tk.Menu(self)
        menu = tk.Menu(barra, tearoff=0)
        menu.add_command(label="Consultar habitaciones", command=self.consultar_habitaciones)
        menu.add_command(label="Salida de huéspedes", command=self.salida_huespedes)
        barra.add_cascade(label="Menú", menu=menu)
        self.config(menu=barra)

        f = tk.Frame(self, padx=20, pady=20)
        f.pack()
        tk.Label(f, text="Hotel", font=("Arial", 14, "bold")).pack(pady=(0, 10))
        tk.Button(f, text="Consultar habitaciones", width=26, command=self.consultar_habitaciones).pack(pady=4)
        tk.Button(f, text="Salida de huéspedes", width=26, command=self.salida_huespedes).pack(pady=4)

    def consultar_habitaciones(self):
        return VentanaHabitaciones(self, self.hotel)

    def salida_huespedes(self, numero_texto=None):
        if numero_texto is None:
            numero_texto = simpledialog.askstring("Salida de huéspedes", "Ingrese número de habitación", parent=self)
            if numero_texto is None:
                return None
        try:
            numero = int(numero_texto)
        except ValueError:
            messagebox.showerror("Error", "Campo nulo o error en formato de número", parent=self)
            return None
        if not 1 <= numero <= 10:
            messagebox.showinfo("Mensaje", "El número de habitación debe estar entre 1 y 10", parent=self)
        elif self.hotel.esta_ocupada(numero):
            return VentanaSalida(self, self.hotel, numero)
        else:
            messagebox.showinfo("Mensaje", "La habitación ingresada no ha sido ocupada", parent=self)
        return None


def main():
    VentanaPrincipal().mainloop()


if __name__ == "__main__":
    main()
