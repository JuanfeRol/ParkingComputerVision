import cv2
import pickle

# --- Configuración Manual ---
VIDEO_PATH = 'video_estacionamiento.mp4' # ¡NUEVO! Ruta al archivo de video
COORD_FILE = 'CarParkPos'                # Nombre del archivo para guardar las coordenadas
WIDTH, HEIGHT = 100, 50                  # Dimensiones aproximadas de cada cajón (ajuste según su imagen)
# ---------------------------

try:
    # Intenta cargar las posiciones guardadas previamente
    with open(COORD_FILE, 'rb') as f:
        posList = pickle.load(f)
except:
    # Si no existe el archivo, inicia con una lista vacía
    posList = []

def mouseClick(events, x, y, flags, params):
    """Función callback para manejar los eventos del ratón."""
    global posList # Necesario para modificar la lista global
    
    # CLICK IZQUIERDO: Añadir un cajón
    if events == cv2.EVENT_LBUTTONDOWN:
        # Almacena solo la esquina superior izquierda (x, y)
        posList.append((x, y)) 
        
    # CLICK DERECHO: Eliminar el cajón más cercano
    if events == cv2.EVENT_RBUTTONDOWN:
        # Crea una copia para iterar y evitar errores al modificar la lista
        for i, pos in enumerate(list(posList)): 
            x1, y1 = pos
            # Verifica si el clic está dentro del rectángulo del cajón
            if x1 < x < x1 + WIDTH and y1 < y < y1 + HEIGHT:
                posList.pop(i)
                break
                
    # Guardar las coordenadas después de cada cambio
    with open(COORD_FILE, 'wb') as f:
        pickle.dump(posList, f)

# --- Cargar el primer frame del video ---
cap = cv2.VideoCapture(VIDEO_PATH)
if not cap.isOpened():
    print(f"ERROR: No se pudo abrir el archivo de video: {VIDEO_PATH}")
    exit()

# Leer el primer frame
success, first_frame = cap.read()
cap.release() # Liberar el objeto de captura de video

if not success:
    print("ERROR: No se pudo leer el primer frame del video.")
    exit()
# ----------------------------------------

# Bucle principal para la selección
while True:
    # Creamos una copia del frame inicial para dibujar los rectángulos en cada iteración
    img = first_frame.copy() 

    # Dibujar los rectángulos seleccionados
    for pos in posList:
        x, y = pos
        # Dibuja el rectángulo con el ancho y alto definidos
        cv2.rectangle(img, pos, (x + WIDTH, y + HEIGHT), (255, 0, 255), 2)

    window_name = "Seleccione Cajones (LMB: Añadir, RMB: Quitar). Presione 'q' para salir"
    cv2.imshow(window_name, img)
    
    # Configurar la función de callback del ratón
    cv2.setMouseCallback(window_name, mouseClick)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cv2.destroyAllWindows()