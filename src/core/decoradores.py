"""Módulo que aloja decoradores"""


def inmutable(*slots: str):
    def decorador(cls):
        init_original = cls.__init__

        def __init__(self, *args, **kwargs):
            object.__setattr__(self, "_inicializando", True)
            try:
                init_original(self, *args, **kwargs)
            finally:
                # 2. Cierra el candado al terminar (incluso si hay error)
                object.__setattr__(self, "_inicializando", False)

        def __setattr__(self, name: str, value) -> None:
            if getattr(self, "_inicializando", False):
                object.__setattr__(self, name, value)
            else:
                raise AttributeError(f"'{cls.__name__}' es inmutable: no se puede modificar '{name}'")

        def __delattr__(self, name: str) -> None:
            raise AttributeError(f"'{cls.__name__}' es inmutable: no se puede eliminar '{name}'")

        plano_clase = {
            k: v for k, v in cls.__dict__.items()
            if k not in ("__dict__", "__weakref__", "__slots__")
        }

        plano_clase["__slots__"] = (*slots, "_inicializando")
        plano_clase["__init__"] = __init__
        plano_clase["__setattr__"] = __setattr__
        plano_clase["__delattr__"] = __delattr__

        return type(cls.__name__, cls.__bases__, plano_clase)

    return decorador
