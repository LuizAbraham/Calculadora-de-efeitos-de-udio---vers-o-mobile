import customtkinter as ctk
from tkinter import messagebox

# Configuração global de aparência
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

def calcular_tempos(bpm):
    if bpm <= 0:
        raise ValueError("O BPM deve ser maior que zero.")

    ms_seminima = 60000 / bpm
    resultados = {}

    divisoes = {
        "Semibreve (1/1)": 4.0,
        "Mínima (1/2)": 2.0,
        "Semínima (1/4)": 1.0,
        "Colcheia (1/8)": 0.5,
        "Semicolcheia (1/16)": 0.25,
        "Fusa (1/32)": 0.125
    }

    for nome, fator in divisoes.items():
        tempo_base = ms_seminima * fator
        delay_normal = tempo_base
        delay_pontuado = tempo_base * 1.5
        delay_tercina = tempo_base / 1.5
        feedback_sugerido = 35 if fator <= 0.5 else 50

        decay_reverb = tempo_base * 4
        predelay_reverb = tempo_base * 0.03125
        room_size = min(100.0, max(10.0, (tempo_base / 500.0) * 40))
        diffusion_reverb = 75.0 if fator <= 0.5 else 60.0

        hz_normal = 1000 / delay_normal if delay_normal > 0 else 0
        hz_pontuado = 1000 / delay_pontuado if delay_pontuado > 0 else 0
        hz_tercina = 1000 / delay_tercina if delay_tercina > 0 else 0

        resultados[nome] = {
            "delay": (float(delay_normal), float(delay_pontuado), float(delay_tercina), float(feedback_sugerido)),
            "reverb": (float(predelay_reverb), float(decay_reverb), float(room_size), float(diffusion_reverb)),
            "lfo": (float(hz_normal), float(hz_pontuado), float(hz_tercina))
        }

    return resultados

class AudioSyncStudioPlugin(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Audio Sync Suite // Studio Rack")
        self.geometry("820x720")
        self.configure(fg_color="#181818")

        # ----------------- PAINEL SUPERIOR (Chassi do Plugin) -----------------
        top_chassis = ctk.CTkFrame(self, fg_color="#1f1f1f", corner_radius=8, border_width=2, border_color="#2c2c2c")
        top_chassis.pack(fill="x", padx=16, pady=16)

        lbl_brand = ctk.CTkLabel(top_chassis, text="AUDIO SYNC SUITE", font=ctk.CTkFont(family="Consolas", size=14, weight="bold"), text_color="#cc9933")
        lbl_brand.pack(side="left", padx=20, pady=12)

        bpm_section = ctk.CTkFrame(top_chassis, fg_color="transparent")
        bpm_section.pack(side="right", padx=15, pady=8)

        lbl_bpm = ctk.CTkLabel(bpm_section, text="BPM:", font=ctk.CTkFont(family="Consolas", size=11, weight="bold"), text_color="#888888")
        lbl_bpm.pack(side="left", padx=5)

        self.entry_bpm = ctk.CTkEntry(bpm_section, font=ctk.CTkFont(family="Consolas", size=13, weight="bold"), width=75, justify="center", fg_color="#0d0d0d", text_color="#ffaa00", border_color="#444444")
        self.entry_bpm.insert(0, "115")
        self.entry_bpm.pack(side="left", padx=5)

        btn_calc = ctk.CTkButton(bpm_section, text="SYNC", font=ctk.CTkFont(family="Consolas", size=11, weight="bold"), fg_color="#ffaa00", text_color="#121212", hover_color="#cc8800", width=70, command=self.atualizar_dados)
        btn_calc.pack(side="left", padx=8)

        # ----------------- ABAS ESTILO RACK DE HARDWARE -----------------
        self.tabview = ctk.CTkTabview(
            self,
            fg_color="#1f1f1f",
            segmented_button_fg_color="#121212",
            segmented_button_selected_color="#ffaa00",
            segmented_button_unselected_color="#262626",
            corner_radius=8,
            border_width=1,
            border_color="#2c2c2c"
        )
        self.tabview.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        self.tab_delay = self.tabview.add(" 🎛️  DELAY RACK ")
        self.tab_reverb = self.tabview.add(" 🌊  REVERB SPACE ")
        self.tab_lfo = self.tabview.add(" 📈  LFO MODULATOR ")

        self.txt_delay = self.criar_visor(self.tab_delay)
        self.txt_reverb = self.criar_visor(self.tab_reverb)
        self.txt_lfo = self.criar_visor(self.tab_lfo)

        self.atualizar_dados()

    def criar_visor(self, parent):
        frame_visor = ctk.CTkFrame(parent, fg_color="#0c0c0c", corner_radius=6, border_width=2, border_color="#1a1a1a")
        frame_visor.pack(fill="both", expand=True, padx=12, pady=12)

        txt = ctk.CTkTextbox(frame_visor, font=ctk.CTkFont(family="Consolas", size=12), fg_color="#0c0c0c", text_color="#ffb300", border_width=0, scrollbar_button_color="#333333", scrollbar_button_hover_color="#ffaa00")
        txt.pack(fill="both", expand=True, padx=10, pady=10)
        return txt

    def atualizar_dados(self):
        try:
            bpm_txt = self.entry_bpm.get().strip().replace(',', '.')
            bpm = float(bpm_txt)
            dados = calcular_tempos(bpm)

            self.txt_delay.delete("0.0", "end")
            self.txt_reverb.delete("0.0", "end")
            self.txt_lfo.delete("0.0", "end")

            d_str = f"===========================================================\n"
            d_str += f"  MASTER DELAY SYNC  //  BPM: {bpm}\n"
            d_str += f"===========================================================\n\n"
            for fig, val in dados.items():
                n, p, t, fb = val["delay"]
                d_str += f" 🔹 [{fig.upper()}]\n"
                d_str += f"     • Normal   : {n:8.2f} ms  ({n/1000:.3f} s)\n"
                d_str += f"     • Pontuado : {p:8.2f} ms  ({p/1000:.3f} s)\n"
                d_str += f"     • Tercina  : {t:8.2f} ms  ({t/1000:.3f} s)\n"
                d_str += f"     • Feedback : ~{fb:.0f}%\n"
                d_str += f"-----------------------------------------------------------\n"
            self.txt_delay.insert("0.0", d_str)

            r_str = f"===========================================================\n"
            r_str += f"  SPATIAL REVERB RACK  //  BPM: {bpm}\n"
            r_str += f"===========================================================\n\n"
            for fig, val in dados.items():
                pre, dec, size, diff = val["reverb"]
                r_str += f" 🔹 [{fig.upper()}]\n"
                r_str += f"     • Pre-delay  : {pre:8.2f} ms\n"
                r_str += f"     • Decay Time : {dec:8.2f} ms  ({dec/1000:.3f} s)\n"
                r_str += f"     • Room Size  : ~{size:5.1f}%\n"
                r_str += f"     • Diffusion  : ~{diff:5.1f}%\n"
                r_str += f"-----------------------------------------------------------\n"
            self.txt_reverb.insert("0.0", r_str)

            l_str = f"===========================================================\n"
            l_str += f"  LFO RATE MODULATOR  //  BPM: {bpm}\n"
            l_str += f"===========================================================\n\n"
            for fig, val in dados.items():
                hz_n, hz_p, hz_t = val["lfo"]
                l_str += f" 🔹 [{fig.upper()}]\n"
                l_str += f"     • Normal   : {hz_n:6.3f} Hz\n"
                l_str += f"     • Pontuado : {hz_p:6.3f} Hz\n"
                l_str += f"     • Tercina  : {hz_t:6.3f} Hz\n"
                l_str += f"-----------------------------------------------------------\n"
            self.txt_lfo.insert("0.0", l_str)

        except ValueError:
            messagebox.showerror("Erro de Entrada", "Por favor, digite um número de BPM válido!")

if __name__ == "__main__":
    app = AudioSyncStudioPlugin()
    app.mainloop()
