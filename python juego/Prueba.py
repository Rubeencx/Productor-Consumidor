import tkinter as tk
import threading, time, random
from PIL import Image, ImageTk, ImageOps
import math

class PecesAnimados:
    def __init__(self, root):
        self.root = root
        self.root.title("Pez productor-consumidor")
        
        # Pantalla completa
        self.root.attributes('-fullscreen', True)
        self.root.bind("<Escape>", lambda e: self.root.destroy())

        # Dimensiones de pantalla
        self.screen_width = self.root.winfo_screenwidth()
        self.screen_height = self.root.winfo_screenheight()

        # Canvas que ocupa toda la pantalla
        self.canvas = tk.Canvas(root, width=self.screen_width, height=self.screen_height)
        self.canvas.pack(fill="both", expand=True)

        # Fondo
        fondo_img = Image.open("fondo3.png").resize((self.screen_width, self.screen_height))
        self.img_fondo = ImageTk.PhotoImage(fondo_img)
        self.canvas.create_image(0, 0, anchor="nw", image=self.img_fondo)

        # Botón pausa
        self.btn_pausa = tk.Button(root, text="⏸ Pausa", command=self.toggle_pausa, width=25, bg="orange")
        self.btn_pausa.place(x=20, y=20)

        # Contador peces
        self.lbl_contador = tk.Label(root, text="Algas: 0", font=("Times new Royal", 25), bg="lightblue")
        self.lbl_contador.place(x=20, y=60)

        # Imagen alga
        algas_img = Image.open("ALGAS01.png").resize((200, 180))
        self.img_algas = ImageTk.PhotoImage(algas_img)

        # Imagen del pez (guardamos original para girar)
        self.pez_base = Image.open("pezl.png").resize((600, 490))
        self.img_pez_der = ImageTk.PhotoImage(self.pez_base)  # pez mirando a la derecha
        self.img_pez_izq = ImageTk.PhotoImage(ImageOps.mirror(self.pez_base))  # pez mirando a la izquierda
        self.img_pez = self.img_pez_der  # imagen inicial

        self.running = True
        self.pausado = False
        self.peces = []

        # Pez especial
        self.pez = self.canvas.create_image(
            self.screen_width//2, self.screen_height - 120,
            image=self.img_pez, anchor="nw"
        )
        self.pez_activado = False
        self.pez_vel = 8  # velocidad

        # Iniciar hilos
        threading.Thread(target=self.productor, daemon=True).start()
        self.animar_pez()

    def toggle_pausa(self):
        self.pausado = not self.pausado
        if self.pausado:
            self.btn_pausa.config(text="▶ Reanudar", bg="lightgreen")
        else:
            self.btn_pausa.config(text="⏸ Pausa", bg="orange")

    def productor(self):
        while self.running:
            if not self.pausado and len(self.peces) < 10:  # límite 10
                x = random.randint(50, self.screen_width - 150)
                y = random.randint(50, self.screen_height - 200)
                alga_id = self.canvas.create_image(x, y, image=self.img_algas, anchor="nw")
                alga = {"id": alga_id, "x": x, "y": y}
                self.peces.append(alga)
                self.actualizar_contador()

            if len(self.peces) >= 10 and not self.pez_activado:
                self.pez_activado = True

            time.sleep(0.5)

    def actualizar_contador(self):
        self.lbl_contador.config(text=f"Algas: {len(self.peces)}")

    def animar_pez(self):
        if self.pez_activado and not self.pausado and self.peces:
            coords = self.canvas.coords(self.pez)
            x_pez, y_pez = coords

            objetivo = min(self.peces, key=lambda p: math.hypot(p['x'] - x_pez, p['y'] - y_pez))
            x_obj, y_obj = objetivo['x'], objetivo['y']

            dx = x_obj - x_pez
            dy = y_obj - y_pez
            distancia = math.hypot(dx, dy)
            if distancia != 0:
                dx_norm = dx / distancia * self.pez_vel
                dy_norm = dy / distancia * self.pez_vel
            else:
                dx_norm = dy_norm = 0

            new_x = x_pez + dx_norm
            new_y = y_pez + dy_norm
            self.canvas.coords(self.pez, new_x, new_y)

            # --- Girar pez según dirección ---
            if dx > 0:
                self.img_pez = self.img_pez_der
            elif dx < 0:
                self.img_pez = self.img_pez_izq
            self.canvas.itemconfig(self.pez, image=self.img_pez)

            # Colisión
            if abs(new_x - x_obj) < 50 and abs(new_y - y_obj) < 40:
                self.canvas.delete(objetivo['id'])
                self.peces.remove(objetivo)
                self.actualizar_contador()

                # Nueva alga
                x_nuevo = random.randint(50, self.screen_width - 150)
                y_nuevo = random.randint(50, self.screen_height - 200)
                alga_id = self.canvas.create_image(x_nuevo, y_nuevo, image=self.img_algas, anchor="nw")
                self.peces.append({"id": alga_id, "x": x_nuevo, "y": y_nuevo})
                self.actualizar_contador()

        self.root.after(50, self.animar_pez)

if __name__ == "__main__":
    root = tk.Tk()
    app = PecesAnimados(root)
    root.mainloop()
