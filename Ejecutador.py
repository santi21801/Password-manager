import ctypes
import json
import os
import shutil
import sys
import textwrap
import traceback

BASE_DIR = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), ".sys_vault_cfg")
os.makedirs(BASE_DIR, exist_ok=True)
if os.name == "nt":
    ctypes.windll.kernel32.SetFileAttributesW(BASE_DIR, 2)

JSON_PATH = os.path.join(BASE_DIR, "data_01.dat")
SECRET_JSON_PATH = os.path.join(BASE_DIR, "data_02.dat")
CODIGO_PATH = os.path.join(BASE_DIR, "cfg.dat")
LOG_PATH = os.path.join(BASE_DIR, "sys.log")
CODIGO_POR_DEFECTO = "santi123"


def MigrarArchivosAntiguos():
    carpetas_posibles = [
        r"C:\Users\ANNABELL\OneDrive\Escritorio",
        r"C:\Users\ANNABELL\OneDrive\Escritorio\Contraseñas base de datos",
        os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__)),
    ]
    mapeo = {
        "Contraseñas.json": JSON_PATH,
        "Contraseñas_Secretas.json": SECRET_JSON_PATH,
        "codigo_secreto.json": CODIGO_PATH,
    }
    for carpeta in carpetas_posibles:
        for nombre_viejo, ruta_nueva in mapeo.items():
            ruta_vieja = os.path.join(carpeta, nombre_viejo)
            if os.path.exists(ruta_vieja):
                if not os.path.exists(ruta_nueva):
                    shutil.move(ruta_vieja, ruta_nueva)
                else:
                    try:
                        os.remove(ruta_vieja)
                    except Exception:
                        pass


MigrarArchivosAntiguos()




def LimpiarPantalla():
    os.system("cls" if os.name == "nt" else "clear")


def RegisterError(mensaje):
    with open(LOG_PATH, "a", encoding="utf-8") as archivo:
        archivo.write(json.dumps(f"[ERROR]: {mensaje}") + "\n")
    print(f"\n[ERROR]: {mensaje}")


def ObtenerCodigoSecreto():
    if os.path.exists(CODIGO_PATH) and os.path.getsize(CODIGO_PATH) > 0:
        try:
            with open(CODIGO_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict) and "codigo" in data and data["codigo"]:
                return str(data["codigo"])
        except Exception:
            pass
    return CODIGO_POR_DEFECTO


def GuardarCodigoSecreto(nuevo_codigo):
    with open(CODIGO_PATH, "w", encoding="utf-8") as f:
        json.dump({"codigo": nuevo_codigo}, f, ensure_ascii=False, indent=4)


def VerificarCodigoSecreto():
    LimpiarPantalla()
    print("╔" + "═" * 44 + "╗")
    print("║            ACCESO ZONA SECRETA             ║")
    print("╚" + "═" * 44 + "╝\n")
    intento = input(" Ingresa el código secreto: ").strip()
    if intento == ObtenerCodigoSecreto():
        return True
    else:
        print("\n [X] Código secreto incorrecto.")
        input("\n Presiona Enter para volver al menú...")
        return False


def CambiarCodigoSecreto():
    LimpiarPantalla()
    print("╔" + "═" * 44 + "╗")
    print("║          CAMBIAR CÓDIGO SECRETO            ║")
    print("╚" + "═" * 44 + "╝\n")
    actual = input(" Ingresa el código actual: ").strip()
    if actual != ObtenerCodigoSecreto():
        print("\n [X] El código actual es incorrecto.")
        input("\n Presiona Enter para volver...")
        return
    nuevo = input(" Ingresa el nuevo código secreto: ").strip()
    if not nuevo:
        print("\n [!] El código no puede estar vacío.")
        input("\n Presiona Enter para volver...")
        return
    confirmar = input(" Confirma el nuevo código secreto: ").strip()
    if nuevo != confirmar:
        print("\n [X] Los códigos no coinciden.")
        input("\n Presiona Enter para volver...")
        return
    GuardarCodigoSecreto(nuevo)
    print("\n [✓] Código secreto actualizado correctamente.")
    input("\n Presiona Enter para volver...")


def CargarDatos(ruta=JSON_PATH):
    if not os.path.exists(ruta) or os.path.getsize(ruta) == 0:
        return []
    try:
        with open(ruta, "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)
        if not isinstance(datos, list):
            return []
        datos_limpios = []
        necesita_guardar = False
        for item in datos:
            if isinstance(item, dict) and "info" in item and "contra" in item:
                datos_limpios.append(item)
            elif isinstance(item, str):
                necesita_guardar = True
                if item.startswith("contra: ") and " info: " in item:
                    partes = item.split(" info: ", 1)
                    contra = partes[0].replace("contra: ", "", 1)
                    info = partes[1]
                    datos_limpios.append({"info": info, "contra": contra})
                else:
                    datos_limpios.append({"info": item, "contra": "---"})
        if necesita_guardar:
            GuardarDatos(datos_limpios, ruta)
        return datos_limpios
    except Exception:
        return []


def GuardarDatos(datos, ruta=JSON_PATH):
    with open(ruta, "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, ensure_ascii=False, indent=4)


def MostrarTabla(datos, titulo="CONTRASEÑAS GUARDADAS"):
    ancho_info = 38
    ancho_contra = 25
    ancho_total = 4 + 3 + ancho_info + 3 + ancho_contra + 4
    print("\n" + "═" * ancho_total)
    print(f" {titulo}")
    print("═" * ancho_total)
    if not datos:
        print(" (No hay contraseñas registradas)")
    else:
        print(f" {'N°':<4} │ {'INFORMACIÓN':<{ancho_info}} │ {'CONTRASEÑA':<{ancho_contra}}")
        print(" " + "─" * (ancho_total - 4))
        for i, item in enumerate(datos, 1):
            lineas_info = textwrap.wrap(str(item["info"]), width=ancho_info) or [""]
            lineas_contra = textwrap.wrap(str(item["contra"]), width=ancho_contra) or [""]
            max_lineas = max(len(lineas_info), len(lineas_contra))
            for j in range(max_lineas):
                num_col = str(i) if j == 0 else ""
                info_col = lineas_info[j] if j < len(lineas_info) else ""
                contra_col = lineas_contra[j] if j < len(lineas_contra) else ""
                print(f" {num_col:<4} │ {info_col:<{ancho_info}} │ {contra_col:<{ancho_contra}}")
            if i < len(datos):
                print(" " + "·" * (ancho_total - 4))
    print("═" * ancho_total)


def CrearContraseña(ruta=JSON_PATH, titulo="CREAR NUEVA CONTRASEÑA"):
    LimpiarPantalla()
    print("╔" + "═" * 44 + "╗")
    print(f"║{titulo:^44}║")
    print("╚" + "═" * 44 + "╝\n")
    info = input(" Información (ej. Gmail, Netflix): ")
    contra = input(" Contraseña: ")
    datos = CargarDatos(ruta)
    datos.append({"info": info, "contra": contra})
    GuardarDatos(datos, ruta)
    print("\n [✓] Contraseña guardada correctamente.")
    input("\n Presiona Enter para volver...")


def VerContraseñas(ruta=JSON_PATH, titulo="CONTRASEÑAS GUARDADAS"):
    LimpiarPantalla()
    datos = CargarDatos(ruta)
    MostrarTabla(datos, titulo)
    input("\n Presiona Enter para volver...")


def BuscarContraseña(ruta=JSON_PATH, titulo="BUSCAR CONTRASEÑA"):
    LimpiarPantalla()
    print("╔" + "═" * 44 + "╗")
    print(f"║{titulo:^44}║")
    print("╚" + "═" * 44 + "╝\n")
    termino = input(" Escribe lo que buscas: ").lower()
    datos = CargarDatos(ruta)
    encontrados = [item for item in datos if termino in str(item["info"]).lower()]
    MostrarTabla(encontrados, f"RESULTADOS PARA: '{termino}'")
    input("\n Presiona Enter para volver...")


def EditarContraseña(ruta=JSON_PATH, titulo="EDITAR CONTRASEÑA"):
    LimpiarPantalla()
    datos = CargarDatos(ruta)
    MostrarTabla(datos, titulo)
    if not datos:
        input("\n Presiona Enter para volver...")
        return
    try:
        indice = int(input("\n Ingresa el N° a editar (0 para cancelar): ")) - 1
        if indice == -1:
            return
        if 0 <= indice < len(datos):
            print("\n (Deja vacío y presiona Enter para mantener el actual)")
            nueva_info = input(f" Nueva info [{datos[indice]['info']}]: ") or datos[indice]["info"]
            nueva_contra = input(f" Nueva contraseña [{datos[indice]['contra']}]: ") or datos[indice]["contra"]
            datos[indice] = {"info": nueva_info, "contra": nueva_contra}
            GuardarDatos(datos, ruta)
            print("\n [✓] Registro actualizado.")
        else:
            print("\n [!] Número fuera de rango.")
    except ValueError:
        print("\n [!] Debes ingresar un número válido.")
    input("\n Presiona Enter para volver...")


def EliminarContraseña(ruta=JSON_PATH, titulo="ELIMINAR CONTRASEÑA"):
    LimpiarPantalla()
    datos = CargarDatos(ruta)
    MostrarTabla(datos, titulo)
    if not datos:
        input("\n Presiona Enter para volver...")
        return
    try:
        indice = int(input("\n Ingresa el N° a eliminar (0 para cancelar): ")) - 1
        if indice == -1:
            return
        if 0 <= indice < len(datos):
            eliminado = datos.pop(indice)
            GuardarDatos(datos, ruta)
            print(f"\n [✓] '{eliminado['info']}' fue eliminado.")
        else:
            print("\n [!] Número fuera de rango.")
    except ValueError:
        print("\n [!] Debes ingresar un número válido.")
    input("\n Presiona Enter para volver...")


def MenuSecreto():
    if not VerificarCodigoSecreto():
        return
    while True:
        try:
            LimpiarPantalla()
            print("╔════════════════════════════════════════════╗")
            print("║       MENÚ DE CONTRASEÑAS SECRETAS         ║")
            print("╠════════════════════════════════════════════╣")
            print("║                                            ║")
            print("║  1. Ver contraseñas secretas               ║")
            print("║  2. Crear contraseña secreta               ║")
            print("║  3. Buscar contraseña secreta              ║")
            print("║  4. Editar contraseña secreta              ║")
            print("║  5. Eliminar contraseña secreta            ║")
            print("║  6. Cambiar código de acceso secreto       ║")
            print("║  7. Volver al menú principal               ║")
            print("║                                            ║")
            print("╚════════════════════════════════════════════╝")
            opcion = input("\n Selecciona una opción (1-7): ")
            if opcion == "1":
                VerContraseñas(SECRET_JSON_PATH, "CONTRASEÑAS SECRETAS")
            elif opcion == "2":
                CrearContraseña(SECRET_JSON_PATH, "CREAR CONTRASEÑA SECRETA")
            elif opcion == "3":
                BuscarContraseña(SECRET_JSON_PATH, "BUSCAR CONTRASEÑA SECRETA")
            elif opcion == "4":
                EditarContraseña(SECRET_JSON_PATH, "EDITAR CONTRASEÑA SECRETA")
            elif opcion == "5":
                EliminarContraseña(SECRET_JSON_PATH, "ELIMINAR CONTRASEÑA SECRETA")
            elif opcion == "6":
                CambiarCodigoSecreto()
            elif opcion == "7":
                break
            else:
                print("\n [!] Opción no válida.")
                input(" Presiona Enter para intentar de nuevo...")
        except Exception:
            RegisterError(traceback.format_exc())
            input()
def Starterprint():
    while True:
        try:
            LimpiarPantalla()
            print("╔════════════════════════════════════════════╗")
            print("║           GESTOR DE CONTRASEÑAS            ║")
            print("╠════════════════════════════════════════════╣")
            print("║                                            ║")
            print("║  1. Ver contraseñas                        ║")
            print("║  2. Crear nueva contraseña                 ║")
            print("║  3. Buscar contraseña                      ║")
            print("║  4. Editar contraseña                      ║")
            print("║  5. Eliminar contraseña                    ║")
            print("║  6. Ver opciones de contraseñas secretas   ║")
            print("║  7. Salir                                  ║")
            print("║                                            ║")
            print("╚════════════════════════════════════════════╝")
            opcion = input("\n Selecciona una opción (1-7): ")
            if opcion == "1":
                VerContraseñas()
            elif opcion == "2":
                CrearContraseña()
            elif opcion == "3":
                BuscarContraseña()
            elif opcion == "4":
                EditarContraseña()
            elif opcion == "5":
                EliminarContraseña()
            elif opcion == "6":
                MenuSecreto()
            elif opcion == "7":
                LimpiarPantalla()
                break
            else:
                print("\n [!] Opción no válida.")
                input(" Presiona Enter para intentar de nuevo...")
        except Exception:
            RegisterError(traceback.format_exc())
            input()

if __name__ == "__main__":  # <--- AQUÍ (penúltima línea, pegado al borde izquierdo)
    Starterprint() 