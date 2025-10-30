import cv2
import numpy as np
import pickle
import csv
import os
from datetime import datetime

# --- Configuración ---
VIDEO_PATH = 'video_estacionamiento.mp4'  # Ruta a su archivo de video
COORD_FILE = 'CarParkPos'                 # Archivo de coordenadas generado
WIDTH, HEIGHT = 100, 50                   # DEBE COINCIDIR con la configuración del picker
PARKING_SPOT_THRESHOLD = 900              # Umbral de píxeles: AJUSTE este valor experimentalmente.
                                          # Un valor bajo (~400-800) sugiere que está libre.
# CSV file to publish states for the web UI
STATE_FILE = 'state.csv'
STATE_CHANGES_FILE = 'state_changes.csv'
# ---------------------

# Cargar las coordenadas de los cajones
try:
    with open(COORD_FILE, 'rb') as f:
        posList = pickle.load(f)
except FileNotFoundError:
    print(f"ERROR: No se encontró el archivo de coordenadas '{COORD_FILE}'. Ejecute 'parking_space_picker.py' primero.")
    exit()

def check_parking_space(img_pro, img):
    """
    Analiza cada cajón para determinar la ocupación y dibuja el resultado.
    Retorna: (spaceCounter, states) donde states es una lista de 'free'|'occupied'
    """
    spaceCounter = 0
    states = []
    
    for pos in posList:
        x, y = pos
        
        # 1. Recortar la Región de Interés (ROI) en la imagen pre-procesada
        img_crop = img_pro[y:y + HEIGHT, x:x + WIDTH]
        
        # 2. Contar los píxeles no-cero (blancos)
        count = cv2.countNonZero(img_crop)
        
        # 3. Determinar el estado por el conteo (umbral)
        if count < PARKING_SPOT_THRESHOLD:
            # LIBRE (Verde)
            color = (0, 255, 0)
            thickness = 5
            spaceCounter += 1
            state = 'free'
        else:
            # OCUPADO (Rojo)
            color = (0, 0, 255)
            thickness = 2
            state = 'occupied'
        states.append(state)
        
        # 4. Dibujar el rectángulo en el frame original (img)
        cv2.rectangle(img, pos, (x + WIDTH, y + HEIGHT), color, thickness)
        
        # Opcional: Mostrar el conteo (útil para ajustar el umbral)
        cv2.putText(img, str(count), (x + 5, y + HEIGHT - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

    # 5. Indicar la cantidad de lugares disponibles / cantidad de lugares totales.
    total_spaces = len(posList)
    text = f'Disponibles: {spaceCounter} / {total_spaces}'
    cv2.putText(img, text, (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 200, 0), 4, cv2.LINE_AA)
    
    return spaceCounter, states

# Iniciar la captura de video

cap = cv2.VideoCapture(VIDEO_PATH)

# track previous states to avoid frequent disk writes
prev_states = None

while True:
    success, img = cap.read()
    if not success:
        # Si el video termina, reinicia
        cap = cv2.VideoCapture(VIDEO_PATH) 
        continue

    # --- Pre-procesamiento del Frame ---
    # La ocupación se detecta mejor en una imagen binaria pre-procesada
    imgGray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    imgBlur = cv2.GaussianBlur(imgGray, (3, 3), 1)
    
    # Umbral Adaptativo: Convierte la imagen a blanco y negro
    # Esto resalta los objetos (carros) contra el fondo (pavimento)
    imgThreshold = cv2.adaptiveThreshold(imgBlur, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                        cv2.THRESH_BINARY_INV, 25, 16)
    
    # Filtros adicionales para suavizar y consolidar las áreas
    imgMedian = cv2.medianBlur(imgThreshold, 5)
    kernel = np.ones((3, 3), np.uint8)
    imgDilate = cv2.dilate(imgMedian, kernel, iterations=1) # Aumenta las áreas blancas

    # Analizar el estado de los cajones
    spaceCounter, states = check_parking_space(imgDilate, img)

    # Escribir el CSV de estado solo si cambió (reduce escrituras)
    try:
        if states != prev_states:
            # write current state snapshot
            with open(STATE_FILE, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['id', 'state'])
                for i, s in enumerate(states):
                    writer.writerow([i, s])

            # append per-spot changes to the change log with timestamp
            try:
                # ensure file has header
                write_header = not os.path.exists(STATE_CHANGES_FILE)
                with open(STATE_CHANGES_FILE, 'a', newline='') as cf:
                    logw = csv.writer(cf)
                    if write_header:
                        logw.writerow(['timestamp', 'id', 'new_state'])
                    if prev_states is None:
                        # on first write, log the initial states as changes
                        for i, s in enumerate(states):
                            logw.writerow([datetime.now().isoformat(), i, s])
                    else:
                        # log only diffs
                        for i, s in enumerate(states):
                            if i >= len(prev_states) or prev_states[i] != s:
                                logw.writerow([datetime.now().isoformat(), i, s])
            except Exception:
                # don't break main loop if logging fails
                pass

            prev_states = list(states)
    except Exception:
        # No bloquear la aplicación si el CSV no se puede escribir
        pass

    # Mostrar resultado
    cv2.imshow("Analisis de Estacionamiento", img)
    
    # Control de la reproducción y salida
    if cv2.waitKey(25) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()