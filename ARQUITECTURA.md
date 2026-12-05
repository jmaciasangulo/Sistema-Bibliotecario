# Sistema Bibliotecario — Especificación y Arquitectura (Bloque 1)

## 1. Visión General del Proyecto
Aplicación de escritorio enfocada en la **interfaz de Administrador** para la gestión integral de una biblioteca. El desarrollo se aborda de manera incremental (por bloques funcionales), aplicando buenas prácticas de ingeniería de software, Programación Orientada a Objetos (POO) y control de versiones profesional.

### Stack Tecnológico
* **Lenguaje:** Python 3
* **Interfaz Gráfica (GUI):** CustomTkinter
* **Manejo de Imágenes:** Pillow (`PIL`)
* **Base de Datos:** SQLite (`sqlite3`)
* **Control de Versiones:** Git y GitHub (flujo basado en ramas `main` + `feature/*`)

---

## 2. Alcance del Bloque 1: Módulo de Acceso y Autenticación
Antes de construir las operaciones de biblioteca (libros, socios, préstamos), el sistema contará con un sistema de arranque y autenticación inspirado en la pantalla de bloqueo de Windows:

### Flujo de Pantallas
1. **Pantalla de Bloqueo (Lock Screen — Estado Inicial):**
   * Se muestra siempre al abrir la aplicación.
   * Contiene fondo de pantalla personalizado, nombre y logotipo del sistema, además de la hora y fecha actualizadas en tiempo real.
   * **Interacción:** Al hacer clic en cualquier parte de la pantalla o presionar la tecla `Enter`, los elementos informativos se desplazan hacia arriba/desaparecen para dar paso a la vista de acceso.
2. **Vista de Desbloqueo / Acceso:**
   * **Caso A — Existen cuentas con sesión guardada:**
     * En la esquina inferior izquierda se muestra un **selector de usuarios** registrados, con un botón de signo **`+`** debajo para agregar una nueva cuenta.
     * Al centro se muestra la **foto de perfil** del usuario seleccionado (avatar gris por defecto hasta que el usuario suba su propia imagen dentro del sistema), su **nombre completo**, una caja de texto para ingresar su **PIN de acceso (4 dígitos)** y el botón **Acceder** (con validación inmediata).
   * **Caso B — No existen cuentas guardadas (o se presiona el botón `+`):**
     * Se despliega el formulario de **Inicio de Sesión** tradicional (correo y contraseña) con opción para cambiar al formulario de **Registro**.
3. **Pantalla de Registro (Pantalla -1):**
   * Solicita:
     * Nombre completo
     * Correo electrónico (único)
     * Contraseña
     * Confirmación de contraseña
     * PIN de acceso numérico de 4 dígitos
   * Asigna automáticamente el avatar gris por defecto.

---

## 3. Arquitectura de Software Elegida
Se implementa una **arquitectura híbrida: Arquitectura en Capas + patrón MVC** en la capa de presentación, garantizando la separación de responsabilidades y evitando mezclar código visual con consultas SQL.

### Estructura de Directorios
```text
sistema-bibliotecario/
├── assets/                 # Recursos multimedia estáticos
│   ├── images/             # Fondos, logotipo, avatar gris por defecto y avatares de usuario
│   └── sounds/             # Efectos de sonido del sistema
├── src/                    # Código fuente principal
│   ├── models/             # Entidades de negocio en POO (ej. Usuario)
│   ├── data/               # Capa de Datos: conexión y consultas SQL a SQLite
│   ├── services/           # Capa de Negocio: reglas, validaciones, hashing y gestión de sesión
│   ├── controllers/        # Controladores MVC: puente entre las vistas y los servicios
│   └── views/              # Capa de Presentación: interfaces gráficas en CustomTkinter
├── main.py                 # Punto de entrada único de la aplicación
├── requirements.txt        # Dependencias exactas del entorno virtual
├── .gitignore              # Exclusión de archivos temporales, entornos y bases de datos locales
├── ARQUITECTURA.md         # Documentación técnica y acuerdos de diseño
└── README.md               # Portada y guía rápida del repositorio