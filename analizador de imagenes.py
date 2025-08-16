import requests
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk


PREDICTION_KEY = "D9kQ5WjZLLIGIhWR29QuCT8ZSgd86ZOMxJBBGUjpa3jzQRriCDulJQQJ99BHACYeBjFXJ3w3AAAIACOGfWDD"
ENDPOINT = "https://jardinbotanico-prediction.cognitiveservices.azure.com/"
PROJECT_ID = "66ec7609-740f-4db8-b918-001b3679d3c3"
PUBLISHED_NAME = "Iteration1"

PREDICTION_URL = f"{ENDPOINT}customvision/v3.0/Prediction/{PROJECT_ID}/classify/iterations/{PUBLISHED_NAME}/image"

predicciones_actuales = []


def seleccionar_imagen():
    ruta = filedialog.askopenfilename(
        title="Seleccionar imagen",
        filetypes=[("Archivos de imagen", "*.jpg;*.jpeg;*.png")]
    )
    if ruta:
        mostrar_imagen(ruta)
        clasificar_imagen(ruta)

def mostrar_imagen(ruta):
    img = Image.open(ruta)
    # Adapta la imagen al tamaño del frame (por ejemplo, 320x230)
    img = img.copy()
    img.thumbnail((320, 230), Image.LANCZOS)
    img_tk = ImageTk.PhotoImage(img)
    lbl_imagen.config(image=img_tk, text="")
    lbl_imagen.image = img_tk

def clasificar_imagen(ruta):
    try:
        headers = {
            "Prediction-Key": PREDICTION_KEY,
            "Content-Type": "application/octet-stream"
        }
        with open(ruta, "rb") as image_data:
            response = requests.post(PREDICTION_URL, headers=headers, data=image_data)
        if response.status_code == 200:
            predicciones = response.json().get("predictions", [])
            rosas = [p for p in predicciones if "rosa" in p["tagName"].lower()]
            otros = [p for p in predicciones if "rosa" not in p["tagName"].lower()]
            resultado = ""
            if rosas:
                resultado += "🌹 Porcentajes de rosas:\n"
                for r in rosas:
                    resultado += f"- {r['tagName']}: {r['probability']*100:.2f}%\n"
            else:
                resultado += "No se detectó ninguna rosa.\n"
            if otros:
                resultado += "\n🌼 Porcentajes de otras flores:\n"
                for o in otros:
                    resultado += f"- {o['tagName']}: {o['probability']*100:.2f}%\n"
            lbl_resultado.config(text=resultado, fg="green")
        else:
            messagebox.showerror("Error", f"Error {response.status_code}: {response.text}")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def mostrar_detalles():
    if not predicciones_actuales:
        return
    
    # Crear ventana de detalles
    ventana_detalles = tk.Toplevel(ventana)
    ventana_detalles.title("Detalles de Predicciones")
    ventana_detalles.geometry("450x400")
    ventana_detalles.configure(bg="#f8f8ff")
    ventana_detalles.resizable(False, False)
    
    # Título
    lbl_titulo_detalles = tk.Label(
        ventana_detalles,
        text="🌼 Todas las Predicciones",
        font=("Arial", 16, "bold"),
        bg="#f8f8ff",
        fg="#2e7d32"
    )
    lbl_titulo_detalles.pack(pady=15)
    

    frame_scroll = tk.Frame(ventana_detalles, bg="white", relief="solid", bd=1)
    frame_scroll.pack(fill="both", expand=True, padx=20, pady=10)

    import tkinter.scrolledtext as scrolledtext
    txt_detalles = scrolledtext.ScrolledText(
        frame_scroll,
        font=("Arial", 11),
        bg="white",
        fg="#333",
        wrap=tk.WORD,
        padx=15,
        pady=15,
        height=15
    )
    txt_detalles.pack(fill="both", expand=True, padx=5, pady=5)
    
 
    predicciones_ordenadas = sorted(predicciones_actuales, key=lambda x: x["probability"], reverse=True)

    texto_detalle = f"Total de predicciones: {len(predicciones_ordenadas)}\n"
    texto_detalle += "=" * 40 + "\n\n"
    
    for i, pred in enumerate(predicciones_ordenadas, 1):
        nombre = pred["tagName"]
        probabilidad = pred["probability"] * 100
        
    
        if i == 1:
            emoji = "🥇"
        elif i == 2:
            emoji = "🥈"
        elif i == 3:
            emoji = "🥉"
        else:
            emoji = f"{i:2d}."
        
        texto_detalle += f"{emoji} {nombre}\n"
        texto_detalle += f"    Probabilidad: {probabilidad:.2f}%\n\n"
    

    txt_detalles.insert("1.0", texto_detalle)
    txt_detalles.config(state="disabled")
    
    
    btn_cerrar = tk.Button(
        ventana_detalles,
        text="Cerrar",
        font=("Arial", 12),
        bg="#4caf50",
        fg="white",
        padx=20,
        pady=5,
        command=ventana_detalles.destroy
    )
    btn_cerrar.pack(pady=15)


ventana = tk.Tk()
ventana.title("Clasificador de Flores - Azure Custom Vision")
ventana.geometry("450x550")
ventana.configure(bg="#f8f8ff")

lbl_titulo = tk.Label(
    ventana, 
    text="Clasificador de Flores 🌺", 
    font=("Arial", 18, "bold"),
    bg="#f8f8ff",
    fg="#2e7d32"
)
lbl_titulo.pack(pady=15)

btn_seleccionar = tk.Button(
    ventana, 
    text="📂 Subir Imagen", 
    font=("Arial", 14, "bold"),
    bg="#4caf50",
    fg="white",
    padx=20,
    pady=8,
    command=seleccionar_imagen
)
btn_seleccionar.pack(pady=10)


frame_imagen = tk.Frame(ventana, bg="white", relief="solid", bd=2)
frame_imagen.pack(pady=15)

lbl_imagen = tk.Label(
    frame_imagen,
    text="📷 Ninguna imagen seleccionada",
    font=("Arial", 12),
    bg="white",
    fg="#666",
    width=40,
    height=18
)
lbl_imagen.pack(padx=10, pady=10)


lbl_resultado = tk.Label(
    ventana, 
    text="Selecciona una imagen para comenzar", 
    font=("Arial", 14, "bold"),
    bg="#f8f8ff",
    fg="#666"
)
lbl_resultado.pack(pady=15)


lbl_info = tk.Label(
    ventana,
    text="Formatos: JPG, JPEG, PNG • Tamaño máximo: 5MB",
    font=("Arial", 10),
    bg="#f8f8ff",
    fg="#999"
)
lbl_info.pack(side="bottom", pady=15)

ventana.mainloop()