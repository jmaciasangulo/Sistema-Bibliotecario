"""Punto de entrada principal de la aplicación PyLibrary."""

from src.views.gestor_transiciones import GestorTransiciones
from src.views.pylibrary import PyLibrary
from src.views.transiciones import TransicionDesplazamientoArriba
from src.views.vistas.pantalla_acceso import PantallaAcceso
from src.views.vistas.pantalla_bloqueo import PantallaBloqueo


def main() -> None:
    """Inicializa la ventana principal y muestra la pantalla de bloqueo."""
    app = PyLibrary()
    gestor = GestorTransiciones()

    def al_desbloquear() -> None:
        # TODO: Conectar con el controlador para decidir entre Caso A y Caso B.
        gestor.cambiar_vista(
            PantallaAcceso(app),
            estrategia=TransicionDesplazamientoArriba(),
        )

    gestor.cambiar_vista(PantallaBloqueo(app, al_desbloquear=al_desbloquear))
    app.mainloop()


if __name__ == "__main__":
    main()
