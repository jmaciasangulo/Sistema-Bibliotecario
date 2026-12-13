"""Ventana principal de la aplicación PyLibrary."""

import customtkinter as ctk

from src.views.estilos import COLOR_FONDO


class PyLibrary(ctk.CTk):
    """Ventana raíz del sistema bibliotecario PyLibrary."""

    ANCHO_INICIAL: int = 1280
    ALTO_INICIAL: int = 720
    ANCHO_MINIMO: int = 1024
    ALTO_MINIMO: int = 640
    COLOR_FONDO: str = COLOR_FONDO

    def __init__(self) -> None:
        super().__init__(fg_color=self.COLOR_FONDO)
        self._vista_actual: ctk.CTkFrame | None = None

        self._set_appearance_mode("light")
        self._configurar_ventana()

    def _configurar_ventana(self) -> None:
        """Configura título, dimensiones, posición centrada y cuadrícula principal."""
        self.title("PyLibrary.")
        self.minsize(self.ANCHO_MINIMO, self.ALTO_MINIMO)

        pos_x = max(0, (self.winfo_screenwidth() - self.ANCHO_INICIAL) // 2)
        pos_y = max(0, (self.winfo_screenheight() - self.ALTO_INICIAL) // 2)
        self.geometry(f"{self.ANCHO_INICIAL}x{self.ALTO_INICIAL}+{pos_x}+{pos_y}")

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

    def mostrar_vista(self, vista: ctk.CTkFrame) -> None:
        """Reemplaza la vista actual por una nueva vista de tipo CTkFrame."""
        if self._vista_actual is not None:
            self._vista_actual.destroy()

        self._vista_actual = vista
        self._vista_actual.grid(row=0, column=0, sticky="nsew")


if __name__ == "__main__":
    app = PyLibrary()
    app.mainloop()
