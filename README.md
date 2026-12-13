# Elementos y Acciones

Juego por turnos contra Ramón controlado por webcam: carta = elemento, gesto con la mano = acción.

## Cómo instalar y jugar

Los pasos marcados con **(1.ª vez)** solo se hacen la primera vez.

### Windows (PowerShell o terminal de VS Code)

1. Tener instalado **Python 3.12** (python.org, marcar "Add Python to PATH") y **Git** (git-scm.com). **(1.ª vez)**
2. Clonar el repositorio: **(1.ª vez)**
   ```
   git clone https://github.com/albertozapatamendez/Proyecto-Visi-n-por-Computador.git
   ```
3. Entrar en la carpeta:
   ```
   cd Proyecto-Visi-n-por-Computador
   ```
4. Crear el entorno virtual: **(1.ª vez)**
   ```
   python -m venv .venv
   ```
5. Activarlo (cada vez que se abre una terminal nueva; debe aparecer `(.venv)`):
   ```
   .venv\Scripts\activate
   ```
   Si da error de permisos, ejecutar una vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y repetir.
6. Instalar las librerías (la 1.ª vez y cuando cambie `requirements.txt`):
   ```
   pip install -r requirements.txt
   ```
7. Jugar:
   ```
   python parte_juego/juego.py
   ```

### Linux (Ubuntu / Lubuntu)

1. Instalar lo necesario (pide la contraseña): **(1.ª vez)**
   ```
   sudo apt install python3-venv python3-pip git
   ```
2. Clonar el repositorio: **(1.ª vez)**
   ```
   git clone https://github.com/albertozapatamendez/Proyecto-Visi-n-por-Computador.git
   ```
3. Entrar en la carpeta:
   ```
   cd Proyecto-Visi-n-por-Computador
   ```
4. Crear el entorno virtual: **(1.ª vez)**
   ```
   python3 -m venv .venv
   ```
5. Activarlo (cada vez que se abre una terminal nueva; debe aparecer `(.venv)`):
   ```
   source .venv/bin/activate
   ```
6. Instalar las librerías (la 1.ª vez y cuando cambie `requirements.txt`):
   ```
   pip install -r requirements.txt
   ```
7. Jugar:
   ```
   python parte_juego/juego.py
   ```

### Actualizar a la última versión

Desde la carpeta del proyecto: `git pull` (en VS Code, botón **Sincronizar**). Después, por si hay librerías nuevas, repetir el paso 6.

### Controles

- **ESPACIO**: empezar / siguiente turno · **R**: nueva partida al acabar · **F11**: pantalla completa ↔ ventana · **F1**: mostrar/ocultar ayuda de teclas · **ESC**: salir.
- Carta y gesto: se detectan por webcam (mantener cada uno ~1 s hasta que se llene su barra). Al empezar tu turno hay que quitar la carta/mano y volver a enseñarla.
- Teclas de prueba: elementos 1 Volcán · 2 Marea · 3 Vendaval · 4 Rayo · 5 Hongo; acciones A Atacar · D Defender · C Curarse · H Huir · G Cargar.

### Problemas típicos

- **Falla al instalar mediapipe:** mirar la versión con `python --version` (`python3 --version` en Linux). Mediapipe puede no funcionar con Python 3.13 o superior; usar Python 3.12.
- **No se ve la webcam:** cerrar otras apps que la usen (Teams, Zoom, el navegador...).
