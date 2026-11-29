"""
====================================================================
 YouTube Downloader - App desktop pessoal
 Feito com Python + CustomTkinter + yt-dlp
====================================================================

 Como usar:
   1. pip install -r requirements.txt
   2. python app.py

 Para gerar o .exe:
   - Execute o arquivo build.bat
====================================================================
"""

import customtkinter as ctk
import yt_dlp
import threading
import queue
import shutil
import os
from pathlib import Path
from tkinter import filedialog, messagebox

# =====================================================================
# CONFIGURAÇÕES
# =====================================================================

# Garante que o ffmpeg instalado pelo app seja encontrado mesmo se o
# PATH do Windows ainda nao tiver sido atualizado nesta sessao.
_ffmpeg_root = Path(os.environ.get("LOCALAPPDATA", "")) / "ffmpeg"
if _ffmpeg_root.exists():
    for _pasta in _ffmpeg_root.iterdir():
        _bin = _pasta / "bin"
        if _bin.exists() and (_bin / "ffmpeg.exe").exists():
            os.environ["PATH"] = str(_bin) + os.pathsep + os.environ.get("PATH", "")
            break

# Aparência do app
ctk.set_appearance_mode("dark")      # "dark", "light" ou "system"
ctk.set_default_color_theme("blue")  # "blue", "green" ou "dark-blue"

# Pasta padrão onde os vídeos serão salvos
PASTA_PADRAO = Path.home() / "Downloads" / "YouTube"

# Opções de qualidade/formato disponíveis no menu
FORMATOS = {
    "Melhor qualidade (vídeo + áudio)": {
        "format": "bestvideo+bestaudio/best",
    },
    "1080p (Full HD)": {
        "format": "bestvideo[height<=1080]+bestaudio/best[height<=1080]",
    },
    "720p (HD)": {
        "format": "bestvideo[height<=720]+bestaudio/best[height<=720]",
    },
    "480p": {
        "format": "bestvideo[height<=480]+bestaudio/best[height<=480]",
    },
    "360p": {
        "format": "bestvideo[height<=360]+bestaudio/best[height<=360]",
    },
    "Áudio apenas (MP3)": {
        "format": "bestaudio/best",
        "codec": "mp3",
    },
    "Áudio apenas (M4A)": {
        "format": "bestaudio/best",
        "codec": "m4a",
    },
}


# =====================================================================
# CLASSE PRINCIPAL DO APP
# =====================================================================

class YouTubeDownloader(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- Janela ---
        self.title("YouTube Downloader")
        self.geometry("760x680")
        self.resizable(False, False)

        # --- Estado interno ---
        self.fila = queue.Queue()          # comunicação thread -> interface
        self.pasta_download = PASTA_PADRAO
        self.baixando = False
        self.cancelar = False

        self._criar_interface()

        # Inicia o loop que processa mensagens da thread de download
        self.after(100, self._processar_fila)

        # Aviso sobre o ffmpeg (necessário para mesclar/converter)
        if not shutil.which("ffmpeg"):
            self._log(
                "⚠️  AVISO: ffmpeg não encontrado no PATH.\n"
                "   Instale o ffmpeg para usar 1080p, 'Melhor qualidade' e áudio MP3/M4A.\n"
                "   Veja o README.md para instruções.\n"
            )

    # -----------------------------------------------------------------
    # INTERFACE
    # -----------------------------------------------------------------

    def _criar_interface(self):
        """Monta todos os elementos da janela."""

        # === Título ===
        titulo = ctk.CTkLabel(
            self,
            text="⬇  YouTube Downloader",
            font=ctk.CTkFont(size=24, weight="bold"),
        )
        titulo.pack(pady=(20, 5))

        subtitulo = ctk.CTkLabel(
            self,
            text="Baixe seus vídeos favoritos com a qualidade que quiser",
            font=ctk.CTkFont(size=13),
            text_color="gray70",
        )
        subtitulo.pack(pady=(0, 20))

        # === URL ===
        frame_url = ctk.CTkFrame(self, fg_color="transparent")
        frame_url.pack(fill="x", padx=30)

        ctk.CTkLabel(frame_url, text="Link do vídeo:", font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w")
        row_url = ctk.CTkFrame(frame_url, fg_color="transparent")
        row_url.pack(fill="x", pady=(5, 0))

        self.entry_url = ctk.CTkEntry(
            row_url,
            placeholder_text="https://www.youtube.com/watch?v=...",
            height=40,
            font=ctk.CTkFont(size=13),
        )
        self.entry_url.pack(side="left", fill="x", expand=True)

        btn_colar = ctk.CTkButton(
            row_url,
            text="📋 Colar",
            width=90,
            height=40,
            command=self._colar_url,
            fg_color="gray30",
            hover_color="gray40",
        )
        btn_colar.pack(side="right", padx=(8, 0))

        # === Formato ===
        frame_formato = ctk.CTkFrame(self, fg_color="transparent")
        frame_formato.pack(fill="x", padx=30, pady=(18, 0))

        ctk.CTkLabel(frame_formato, text="Qualidade / Formato:", font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w")

        self.combo_formato = ctk.CTkComboBox(
            frame_formato,
            values=list(FORMATOS.keys()),
            height=38,
            font=ctk.CTkFont(size=13),
            state="readonly",
        )
        self.combo_formato.set("720p (HD)")
        self.combo_formato.pack(fill="x", pady=(5, 0))

        # === Pasta de destino ===
        frame_pasta = ctk.CTkFrame(self, fg_color="transparent")
        frame_pasta.pack(fill="x", padx=30, pady=(18, 0))

        ctk.CTkLabel(frame_pasta, text="Salvar em:", font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w")

        row_pasta = ctk.CTkFrame(frame_pasta, fg_color="transparent")
        row_pasta.pack(fill="x", pady=(5, 0))

        self.label_pasta = ctk.CTkLabel(
            row_pasta,
            text=str(self.pasta_download),
            font=ctk.CTkFont(size=12),
            text_color="gray70",
            anchor="w",
        )
        self.label_pasta.pack(side="left", fill="x", expand=True)

        btn_pasta = ctk.CTkButton(
            row_pasta,
            text="📁 Escolher",
            width=110,
            height=36,
            command=self._escolher_pasta,
            fg_color="gray30",
            hover_color="gray40",
        )
        btn_pasta.pack(side="right", padx=(8, 0))

        # === Botões de ação ===
        frame_botoes = ctk.CTkFrame(self, fg_color="transparent")
        frame_botoes.pack(fill="x", padx=30, pady=(22, 0))

        self.btn_download = ctk.CTkButton(
            frame_botoes,
            text="⬇  Baixar",
            height=45,
            font=ctk.CTkFont(size=15, weight="bold"),
            command=self._iniciar_download,
        )
        self.btn_download.pack(side="left", fill="x", expand=True)

        self.btn_cancelar = ctk.CTkButton(
            frame_botoes,
            text="✖  Cancelar",
            width=120,
            height=45,
            font=ctk.CTkFont(size=14),
            fg_color="#a02020",
            hover_color="#c03030",
            command=self._cancelar_download,
            state="disabled",
        )
        self.btn_cancelar.pack(side="right", padx=(10, 0))

        # === Barra de progresso ===
        self.barra_progresso = ctk.CTkProgressBar(self, height=10)
        self.barra_progresso.pack(fill="x", padx=30, pady=(20, 0))
        self.barra_progresso.set(0)

        self.label_progresso = ctk.CTkLabel(
            self,
            text="Pronto para baixar",
            font=ctk.CTkFont(size=12),
            text_color="gray70",
        )
        self.label_progresso.pack(pady=(5, 0))

        # === Log / Status ===
        ctk.CTkLabel(
            self,
            text="Log de atividades:",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).pack(anchor="w", padx=30, pady=(18, 0))

        self.log = ctk.CTkTextbox(
            self,
            height=160,
            font=ctk.CTkFont(size=12, family="Consolas"),
            state="disabled",
        )
        self.log.pack(fill="both", expand=True, padx=30, pady=(5, 10))

        btn_limpar = ctk.CTkButton(
            self,
            text="Limpar log",
            width=100,
            height=30,
            fg_color="gray30",
            hover_color="gray40",
            command=self._limpar_log,
        )
        btn_limpar.pack(pady=(0, 15))

    # -----------------------------------------------------------------
    # FUNÇÕES DA INTERFACE
    # -----------------------------------------------------------------

    def _log(self, mensagem):
        """Escreve uma mensagem na caixa de log."""
        self.log.configure(state="normal")
        self.log.insert("end", mensagem + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def _limpar_log(self):
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.configure(state="disabled")

    def _colar_url(self):
        """Cola o conteúdo da área de transferência no campo de URL."""
        try:
            texto = self.clipboard_get()
            self.entry_url.delete(0, "end")
            self.entry_url.insert(0, texto.strip())
        except Exception:
            self._log("❌  Não foi possível colar da área de transferência.")

    def _escolher_pasta(self):
        """Abre o seletor de pasta."""
        pasta = filedialog.askdirectory(initialdir=str(self.pasta_download))
        if pasta:
            self.pasta_download = Path(pasta)
            self.label_pasta.configure(text=str(self.pasta_download))

    def _set_progresso(self, valor, texto):
        self.barra_progresso.set(valor)
        self.label_progresso.configure(text=texto)

    # -----------------------------------------------------------------
    # DOWNLOAD
    # -----------------------------------------------------------------

    def _iniciar_download(self):
        """Inicia o download em uma thread separada."""
        url = self.entry_url.get().strip()

        if not url:
            messagebox.showwarning("Atenção", "Cole um link do YouTube antes de baixar.")
            return

        if "youtube.com" not in url and "youtu.be" not in url:
            messagebox.showwarning("Atenção", "O link parece não ser do YouTube.")
            return

        if self.baixando:
            return

        self.baixando = True
        self.cancelar = False
        self.btn_download.configure(state="disabled")
        self.btn_cancelar.configure(state="normal")
        self._set_progresso(0, "Preparando download...")
        self._log(f"\n▶  Iniciando: {url}")

        thread = threading.Thread(target=self._thread_download, args=(url,), daemon=True)
        thread.start()

    def _cancelar_download(self):
        """Sinaliza para a thread de download cancelar."""
        self.cancelar = True
        self._log("⏹  Cancelamento solicitado...")
        self.btn_cancelar.configure(state="disabled")

    def _thread_download(self, url):
        """Executa o download (roda em thread separada)."""
        try:
            # Cria a pasta se não existir
            self.pasta_download.mkdir(parents=True, exist_ok=True)

            nome_formato = self.combo_formato.get()
            config = FORMATOS[nome_formato]

            opcoes = {
                "format": config["format"],
                "outtmpl": str(self.pasta_download / "%(title)s [%(id)s].%(ext)s"),
                "noplaylist": True,
                "quiet": True,
                "no_warnings": False,
                "progress_hooks": [self._hook_progresso],
                "overwrites": True,
            }

            # Se for áudio, configura a extração/conversão
            if "codec" in config:
                codec = config["codec"]
                opcoes["postprocessors"] = [{
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": codec,
                    "preferredquality": "192",
                }]
                self.fila.put(("log", f"🎵  Extraindo áudio em {codec.upper()}..."))
            else:
                self.fila.put(("log", f"🎬  Formato: {nome_formato}"))

            with yt_dlp.YoutubeDL(opcoes) as ydl:
                info = ydl.extract_info(url, download=True)
                titulo = info.get("title", "vídeo")
                self.fila.put(("log", f"✅  Concluído: {titulo}"))

            self.fila.put(("sucesso", None))

        except Exception as e:
            erro = str(e)
            if "cancelado" in erro.lower():
                self.fila.put(("log", "⏹  Download cancelado."))
                self.fila.put(("cancelado", None))
            else:
                self.fila.put(("erro", erro))

    def _hook_progresso(self, d):
        """Callback chamado pelo yt-dlp durante o download."""
        if self.cancelar:
            raise Exception("Download cancelado pelo usuário")

        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            baixado = d.get("downloaded_bytes", 0)

            if total and total > 0:
                pct = baixado / total
                porcentagem = f"{pct * 100:.1f}%"
            else:
                pct = 0
                porcentagem = "?"

            velocidade = d.get("speed")
            vel_txt = f"{velocidade / 1024 / 1024:.1f} MB/s" if velocidade else "?"

            eta = d.get("eta")
            eta_txt = f"~{eta}s" if eta else "?"

            self.fila.put((
                "progresso",
                (pct, f"{porcentagem}  |  {vel_txt}  |  restante: {eta_txt}"),
            ))

        elif d["status"] == "finished":
            self.fila.put(("progresso", (1.0, "Processando / convertendo...")))

    # -----------------------------------------------------------------
    # FILA DE MENSAGENS (thread -> interface)
    # -----------------------------------------------------------------

    def _processar_fila(self):
        """Processa mensagens enviadas pela thread de download."""
        try:
            while True:
                tipo, dados = self.fila.get_nowait()

                if tipo == "log":
                    self._log(dados)

                elif tipo == "progresso":
                    valor, texto = dados
                    self._set_progresso(valor, texto)

                elif tipo == "sucesso":
                    self._set_progresso(1.0, "✅  Download concluído!")
                    self._finalizar()

                elif tipo == "erro":
                    self._set_progresso(0, "❌  Erro no download")
                    self._log(f"❌  Erro: {dados}")
                    self._finalizar()

                elif tipo == "cancelado":
                    self._set_progresso(0, "⏹  Cancelado")
                    self._finalizar()

        except queue.Empty:
            pass

        self.after(100, self._processar_fila)

    def _finalizar(self):
        """Volta o app ao estado pronto para novo download."""
        self.baixando = False
        self.cancelar = False
        self.btn_download.configure(state="normal")
        self.btn_cancelar.configure(state="disabled")


# =====================================================================
# INÍCIO
# =====================================================================

if __name__ == "__main__":
    app = YouTubeDownloader()
    app.mainloop()
