# Elementos y Acciones (versión portable)

Juego por turnos contra Ramón controlado por webcam: carta = elemento, gesto con la mano = acción.
Esta carpeta tiene solo lo necesario para jugar. Hace falta **Python 3.12** y una **webcam**.

Los pasos marcados con **(1.ª vez)** solo se hacen la primera vez.

## Windows (PowerShell)

1. Instalar **Python 3.12** desde python.org (marcar "Add Python to PATH"). **(1.ª vez)**
2. Abrir una terminal **dentro de esta carpeta** (`juego_portable`).
3. Crear el entorno virtual: **(1.ª vez)**
   ```
   python -m venv .venv
   ```
4. Activarlo (cada vez que se abre una terminal nueva; debe aparecer `(.venv)`):
   ```
   .venv\Scripts\activate
   ```
   Si da error de permisos, ejecutar una vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y repetir.
5. Instalar las librerías: **(1.ª vez)**
   ```
   pip install -r requirements.txt
   ```
6. Jugar:
   ```
   python parte_juego/juego.py
   ```

## Linux (Ubuntu / Lubuntu)

1. Instalar lo necesario (pide la contraseña): **(1.ª vez)**
   ```
   sudo apt install python3-venv python3-pip
   ```
2. Abrir una terminal **dentro de esta carpeta** (`juego_portable`).
3. Crear el entorno virtual: **(1.ª vez)**
   ```
   python3 -m venv .venv
   ```
4. Activarlo (cada vez que se abre una terminal nueva; debe aparecer `(.venv)`):
   ```
   source .venv/bin/activate
   ```
5. Instalar las librerías: **(1.ª vez)**
   ```
   pip install -r requirements.txt
   ```
6. Jugar:
   ```
   python parte_juego/juego.py
   ```

## Controles

- **ESPACIO**: empezar / siguiente turno · **R**: nueva partida al acabar · **F11**: pantalla completa ↔ ventana · **F1**: mostrar/ocultar ayuda de teclas · **ESC**: salir.
- Carta y gesto: se detectan por webcam (mantener cada uno ~1 s hasta que se llene su barra). Al empezar tu turno hay que quitar la carta/mano y volver a enseñarla.
- Gestos: puño = Atacar · palma abierta = Defender · pulgar arriba = Curarse · "te quiero" 🤟 = Huir · índice arriba = Cargar.
- Teclas de prueba: elementos 1 Volcán · 2 Marea · 3 Vendaval · 4 Rayo · 5 Hongo; acciones A Atacar · D Defender · C Curarse · H Huir · G Cargar.

## Problemas típicos

- **Falla al instalar mediapipe:** mirar la versión con `python --version` (`python3 --version` en Linux). Mediapipe puede no funcionar con Python 3.13 o superior; usar Python 3.12.
- **No se ve la webcam:** cerrar otras apps que la usen (Teams, Zoom, el navegador...).
