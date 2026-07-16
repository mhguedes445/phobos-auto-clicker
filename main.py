import customtkinter as ctk
import threading
import time
import ctypes
from pynput.mouse import Controller, Button
from pynput.keyboard import Listener as KeyListener, Key

def get_keyboard_layout():
    """
    Consulta a API do Windows para descobrir o layout de teclado ativo
    na janela (thread) atual em primeiro plano.
    """
    # Carrega a biblioteca user32 do Windows
    user32 = ctypes.WinDLL('user32', use_last_error=True)
    
    # Pega o ID da thread da janela que está em foco no momento
    fg_window = user32.GetForegroundWindow()
    thread_id = user32.GetWindowThreadProcessId(fg_window, 0)
    
    # Retorna o identificador do layout (ex: 0x04160416 para PT-BR)
    layout_id = user32.GetKeyboardLayout(thread_id)
    
    # Extrai apenas o ID do idioma (os últimos 4 dígitos em hexadecimal)
    lang_id = layout_id & 0xFFFF
    
    # Dicionário com os layouts mais comuns
    layouts = {
        0x0416: "Português (Brasil ABNT/ABNT2)",
        0x0409: "Inglês (EUA)",
        0x0809: "Inglês (Reino Unido)",
        0x0816: "Português (Portugal)",
        0x0C0A: "Espanhol (Espanha)"
    }
    
    return layouts.get(lang_id, f"Layout Desconhecido (Hex: {hex(lang_id)})")

class ClickerEngine(threading.Thread):
    def __init__(self, on_finish_callback=None):
        super().__init__(daemon=True)
        self.on_finish_callback = on_finish_callback
        self.mouse = Controller()
        self.running = False
        self.program_running = True
        
        # Parâmetros padrão
        self.interval = 0.1
        self.mouse_button = Button.left
        self.click_type = "Único"
        self.repeat_mode = "Infinito"
        self.repeat_count = 1
        
        self.clicks_done = 0

    def start_clicking(self):
        self.clicks_done = 0
        self.running = True

    def stop_clicking(self):
        self.running = False

    def exit(self):
        self.stop_clicking()
        self.program_running = False

    def run(self):
        while self.program_running:
            if self.running:
                # Determina se é clique único ou duplo
                if self.click_type == "Duplo":
                    self.mouse.click(self.mouse_button, 2)
                else:
                    self.mouse.click(self.mouse_button, 1)
                
                self.clicks_done += 1
                
                # Para se o modo for finito e atingiu o limite
                if self.repeat_mode == "Finito" and self.clicks_done >= self.repeat_count:
                    self.stop_clicking()
                    if self.on_finish_callback:
                        self.on_finish_callback()
                
                time.sleep(self.interval)
            else:
                time.sleep(0.1)

class ClickerInterface(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("phobos auto clicker")
        self.geometry("500x530")
        self.minsize(500, 530)
        ctk.set_appearance_mode("dark")

        layout_atual = get_keyboard_layout()
        self.lbl_layout = ctk.CTkLabel(self, text=f"Teclado detectado: {layout_atual}", font=("Comic Sans MS", 10), text_color="gray")
        self.lbl_layout.pack(side="bottom", pady=5)
        
        
        self.engine = ClickerEngine(on_finish_callback=self.reset_buttons)
        self.engine.start()

        # Atalho padrão
        self.hotkey = Key.f6
        self.recording_hotkey = False

        # Interface
        # 1. Intervalo
        self.frame_interval = self.create_section("Intervalo de Clique")
        self.hours = self.create_entry(self.frame_interval, "0", "horas")
        self.mins = self.create_entry(self.frame_interval, "0", "mins")
        self.secs = self.create_entry(self.frame_interval, "0", "segs")
        self.msecs = self.create_entry(self.frame_interval, "100", "ms")

        # 2. Opções e Repetição
        self.mid_container = ctk.CTkFrame(self, fg_color="transparent")
        self.mid_container.pack(fill="x", padx=20, pady=10)
        
        self.frame_options = self.create_section("Opções de Clique", master=self.mid_container, side="left")
        self.btn_select = ctk.CTkOptionMenu(self.frame_options, values=["Esquerdo", "Direito", "Meio"], width=120)
        self.btn_select.pack(pady=5)
        self.type_select = ctk.CTkOptionMenu(self.frame_options, values=["Único", "Duplo"], width=120)
        self.type_select.pack(pady=5)

        self.frame_repeat = self.create_section("Repetição", master=self.mid_container, side="right")
        self.repeat_var = ctk.StringVar(value="Infinito")
        ctk.CTkRadioButton(self.frame_repeat, font=("Comic Sans MS", 12, "bold"), text="Repetir até parar", variable=self.repeat_var, value="Infinito").pack(anchor="w", pady=5)
        
        fin_frame = ctk.CTkFrame(self.frame_repeat, fg_color="transparent")
        fin_frame.pack(fill="x", pady=5)
        ctk.CTkRadioButton(fin_frame, font=("Comic Sans MS", 12, "bold"), text="Repetir ", variable=self.repeat_var, value="Finito").pack(side="left")
        self.repeat_entry = ctk.CTkEntry(fin_frame, width=50, placeholder_text="1")
        self.repeat_entry.pack(side="left", padx=5)

        # 3. Atalho/Tecla
        self.frame_hotkey = self.create_section("Atalho de Ativação")
        self.lbl_hotkey = ctk.CTkLabel(self.frame_hotkey, font=("Comic Sans MS", 12, "bold"), text=f"Atalho atual: {self.format_key(self.hotkey)}")
        self.lbl_hotkey.pack(side="left", padx=10)
        self.btn_change_hotkey = ctk.CTkButton(self.frame_hotkey, font=("Comic Sans MS", 12, "bold"), text="Alterar Atalho", command=self.start_record_hotkey)
        self.btn_change_hotkey.pack(side="right", padx=10)

        # 4. Botões de Ação
        self.btn_start = ctk.CTkButton(self, font=("Comic Sans MS", 12, "bold"), text=f"INICIAR ({self.format_key(self.hotkey)})", fg_color="green", hover_color="#006400", height=45, command=self.toggle_engine)
        self.btn_start.pack(fill="x", padx=20, pady=5)
        self.btn_stop = ctk.CTkButton(self, font=("Comic Sans MS", 12, "bold"), text=f"PARAR ({self.format_key(self.hotkey)})", fg_color="red", hover_color="#8b0000", height=45, state="disabled", command=self.toggle_engine)
        self.btn_stop.pack(fill="x", padx=20, pady=5)

        self.keyboard_listener = KeyListener(on_press=self.on_key_press)
        self.keyboard_listener.start()

    # Funções Auxiliares
    def create_section(self, title, master=None, side="top"):
        f = ctk.CTkFrame(master or self)
        f.pack(side=side, fill="both", expand=True, padx=20, pady=10)
        ctk.CTkLabel(f, text=title, font=("Comic Sans MS", 12, "bold"), text_color="#aa3cc0").pack(anchor="nw", padx=10, pady=(5,0))
        return f

    def create_entry(self, master, default, label_text):
        container = ctk.CTkFrame(master, fg_color="transparent")
        container.pack(side="left", padx=5, pady=10)
        e = ctk.CTkEntry(container, width=50)
        e.insert(0, default)
        e.pack(side="left")
        ctk.CTkLabel(container, text=label_text, font=("Comic Sans MS", 10)).pack(side="left", padx=3)
        return e

    def format_key(self, key):
        """Formata a tecla pressionada para um texto bonito na UI"""
        if hasattr(key, 'char') and key.char:
            return str(key.char).upper()
        return str(key).replace('Key.', '').upper()

    # Lógica de Atalho
    def start_record_hotkey(self):
        """Coloca o app em modo de escuta para o novo atalho"""
        self.recording_hotkey = True
        self.lbl_hotkey.configure(text="Pressione qualquer tecla...")
        self.btn_change_hotkey.configure(state="disabled")

    def update_ui_hotkey(self):
        """Atualiza os textos da interface após salvar o novo atalho"""
        key_str = self.format_key(self.hotkey)
        self.lbl_hotkey.configure(text=f"Atalho atual: {key_str}")
        self.btn_start.configure(text=f"INICIAR ({key_str})")
        self.btn_stop.configure(text=f"PARAR ({key_str})")
        self.btn_change_hotkey.configure(state="normal")

    def on_key_press(self, key):
        """Disparado globalmente sempre que uma tecla é pressionada"""
        if self.recording_hotkey:
            self.hotkey = key
            self.recording_hotkey = False
            self.after(0, self.update_ui_hotkey)
            return

        if key == self.hotkey:
            self.after(0, self.toggle_engine)

    def toggle_engine(self):
        if self.recording_hotkey: 
            return # Evita ligar o clicker enquanto estiver trocando a tecla
        
        if not self.engine.running:
            try:
                h = int(self.hours.get() or 0)
                m = int(self.mins.get() or 0)
                s = int(self.secs.get() or 0)
                ms = int(self.msecs.get() or 0)
                self.engine.interval = (h * 3600) + (m * 60) + s + (ms / 1000.0)
                
                # Previne crash se algum desafortunado colocar 0
                if self.engine.interval <= 0:
                    self.engine.interval = 0.01 
            except ValueError:

                texto_original = self.btn_start.cget("text")
                cor_original = self.btn_start.cget("fg_color")

                self.btn_start.configure(text="ERRO: Apenas Números!", fg_color="#b91c1c")

                restaurar_botao = lambda: self.btn_start.configure(text=texto_original, fg_color=cor_original)

                self.after(2000, restaurar_botao)  # Restaura o botão após 2 segundos

                return # Ignora caso haja letras no input de tempo

            # Configurações do mouse
            btn_map = {"Esquerdo": Button.left, "Direito": Button.right, "Meio": Button.middle}
            self.engine.mouse_button = btn_map[self.btn_select.get()]
            self.engine.click_type = self.type_select.get()
            self.engine.repeat_mode = self.repeat_var.get()
            
            # Configuração de repetição
            try:
                self.engine.repeat_count = int(self.repeat_entry.get() or 1)
            except ValueError:
                self.engine.repeat_count = 1
            
            # Atualiza estados
            self.engine.start_clicking()
            self.btn_start.configure(state="disabled")
            self.btn_stop.configure(state="normal")
        else:
            self.engine.stop_clicking()
            self.btn_start.configure(state="normal")
            self.btn_stop.configure(state="disabled")

    def destroy(self):
        """Garante que a thread do mouse e de teclado sejam mortas ao fechar no 'X'"""
        self.engine.exit()
        super().destroy()

    def reset_buttons(self):
        """Chamado pelo motor quando os cliques finitos terminam"""
        self.after(0, self._update_buttons_to_stopped)

    def _update_buttons_to_stopped(self):
        self.btn_start.configure(state="normal")
        self.btn_stop.configure(state="disabled")

if __name__ == "__main__":
    app = ClickerInterface()
    app.protocol("WM_DELETE_WINDOW", app.destroy) 
    app.mainloop()