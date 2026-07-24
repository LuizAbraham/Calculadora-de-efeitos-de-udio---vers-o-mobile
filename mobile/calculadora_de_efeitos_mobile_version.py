import flet as ft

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

def main(page: ft.Page):
    page.title = "Audio Sync Mobile"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#181818"
    page.padding = 16
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    # Campo de BPM
    txt_bpm = ft.TextField(
        value="115",
        label="BPM",
        text_align=ft.TextAlign.CENTER,
        width=120,
        text_style=ft.TextStyle(color="#ffaa00", weight=ft.FontWeight.BOLD, font_family="Consolas"),
        border_color="#444444",
        focused_border_color="#ffaa00"
    )

    # Visores de saída para cada efeito
    txt_delay_view = ft.Text(value="Insira o BPM e clique em Sync", font_family="Consolas", size=12, color="#ffb300")
    txt_reverb_view = ft.Text(value="Insira o BPM e clique em Sync", font_family="Consolas", size=12, color="#ffb300")
    txt_lfo_view = ft.Text(value="Insira o BPM e clique em Sync", font_family="Consolas", size=12, color="#ffb300")

    def atualizar(e):
        try:
            bpm_val = float(txt_bpm.value.strip().replace(',', '.'))
            dados = calcular_tempos(bpm_val)

            # Formatar Delay
            d_str = f"=== MASTER DELAY (BPM: {bpm_val}) ===\n\n"
            for fig, val in dados.items():
                n, p, t, fb = val["delay"]
                d_str += f"[{fig}]\n"
                d_str += f" • Normal: {n:.2f} ms ({n/1000:.3f}s)\n"
                d_str += f" • Pontuado: {p:.2f} ms | Tercina: {t:.2f} ms\n"
                d_str += f" • Feedback Sugerido: ~{fb:.0f}%\n"
                d_str += "-" * 32 + "\n"
            txt_delay_view.value = d_str

            # Formatar Reverb
            r_str = f"=== SPATIAL REVERB (BPM: {bpm_val}) ===\n\n"
            for fig, val in dados.items():
                pre, dec, size, diff = val["reverb"]
                r_str += f"[{fig}]\n"
                r_str += f" • Pre-delay: {pre:.2f} ms\n"
                r_str += f" • Decay: {dec:.2f} ms ({dec/1000:.3f}s)\n"
                r_str += f" • Room Size: ~{size:.1f}% | Diff: ~{diff:.1f}%\n"
                r_str += "-" * 32 + "\n"
            txt_reverb_view.value = r_str

            # Formatar LFO
            l_str = f"=== LFO MODULATOR (BPM: {bpm_val}) ===\n\n"
            for fig, val in dados.items():
                hz_n, hz_p, hz_t = val["lfo"]
                l_str += f"[{fig}]\n"
                l_str += f" • Normal: {hz_n:.3f} Hz\n"
                l_str += f" • Pontuado: {hz_p:.3f} Hz | Tercina: {hz_t:.3f} Hz\n"
                l_str += "-" * 32 + "\n"
            txt_lfo_view.value = l_str

            page.update()
        except ValueError:
            txt_delay_view.value = "Erro: Digite um BPM válido!"
            page.update()

    btn_sync = ft.ElevatedButton(
        text="SYNC",
        color="#181818",
        bgcolor="#ffaa00",
        on_click=atualizar,
        width=100
    )

    # Layout superior (Topo do App)
    header = ft.Row(
        [
            ft.Text("AUDIO SYNC", weight=ft.FontWeight.BOLD, color="#cc9933", size=16, font_family="Consolas"),
            txt_bpm,
            btn_sync
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        vertical_alignment=ft.CrossAxisAlignment.CENTER
    )

    # Criação das Abas Estilizadas para Mobile
    tabs = ft.Tabs(
        selected_index=0,
        animation_duration=300,
        tabs=[
            ft.Tab(
                text="Delay",
                content=ft.Container(
                    content=ft.ListView([txt_delay_view], padding=10),
                    bgcolor="#0c0c0c",
                    border_radius=8,
                    padding=10,
                    margin=ft.margin.only(top=10)
                )
            ),
            ft.Tab(
                text="Reverb",
                content=ft.Container(
                    content=ft.ListView([txt_reverb_view], padding=10),
                    bgcolor="#0c0c0c",
                    border_radius=8,
                    padding=10,
                    margin=ft.margin.only(top=10)
                )
            ),
            ft.Tab(
                text="LFO",
                content=ft.Container(
                    content=ft.ListView([txt_lfo_view], padding=10),
                    bgcolor="#0c0c0c",
                    border_radius=8,
                    padding=10,
                    margin=ft.margin.only(top=10)
                )
            ),
        ],
        expand=1
    )

    page.add(header, ft.Divider(height=10, color="transparent"), tabs)

    # Executa o cálculo inicial ao abrir
    atualizar(None)

if __name__ == "__main__":
    ft.app(target=main)
