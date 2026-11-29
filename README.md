# YouTube Downloader

App desktop pessoal para baixar vídeos do YouTube com a qualidade/formato desejado.

> **Nota:** Use apenas para vídeos seus, Creative Commons, domínio público ou conteúdo que você tenha permissão para baixar. O download de conteúdo protegido pode violar os Termos de Serviço do YouTube.

---

## Funcionalidades

- Colar link do YouTube (botão "Colar" ou Ctrl+V)
- Escolher qualidade: melhor qualidade, 1080p, 720p, 480p, 360p
- Baixar só áudio em MP3 ou M4A
- Escolher pasta de destino
- Barra de progresso com velocidade e tempo restante
- Botão de cancelar
- Log de atividades

---

## Como usar (primeira vez)

### 1. Instalar as dependências

Abra o terminal (PowerShell) dentro da pasta `youtube-downloader` e execute:

```powershell
pip install -r requirements.txt
```

### 2. ffmpeg ✅ (já instalado e configurado)

O **ffmpeg 9.1** já foi baixado e configurado automaticamente neste computador:

- Instalado em: `%LOCALAPPDATA%\ffmpeg\ffmpeg-9.1-essentials_build\bin`
- Adicionado ao PATH do seu usuário

> O app também detecta o ffmpeg automaticamente, então funciona mesmo em terminais que ainda não pegaram a mudança do PATH. **Não é preciso fazer nada.**

Para verificar (em um terminal novo):

```powershell
ffmpeg -version
```

### 3. Rodar o app

```powershell
python app.py
```

---

## Como gerar o executável (.exe)

Depois de seguir os passos acima, execute:

```cmd
build.bat
```

O arquivo `YouTubeDownloader.exe` será criado dentro da pasta `dist`.

Você pode copiar esse `.exe` para onde quiser e rodar sem precisar do Python instalado.

---

## Estrutura de arquivos

```
youtube-downloader/
├── app.py              ← código principal
├── requirements.txt    ← dependências Python
├── build.bat           ← gera o .exe
├── README.md           ← este arquivo
└── dist/               ← criado após o build (contém o .exe)
```

---

## Solução de problemas

| Problema | Solução |
|----------|---------|
| "ffmpeg não encontrado" no log | O ffmpeg está em `%LOCALAPPDATA%\ffmpeg`. Se foi movido, reinstale (ver abaixo) |
| Erro ao baixar 1080p | Verifique se o ffmpeg está acessível; 720p ou menos funciona sem ele |
| "Vídeo indisponível" | O vídeo pode ser privado, removido ou restrito por região |
| App não abre | Rode `python app.py` no terminal para ver a mensagem de erro |

---

## Como funciona (resumo técnico)

- **CustomTkinter** → interface gráfica moderna
- **yt-dlp** → biblioteca que faz o download real (é a mais usada e atualizada)
- **thread separada** → o download roda em segundo plano, então a janela não trava
- **fila (queue)** → a thread envia atualizações de progresso para a interface
- **PyInstaller** → empacota tudo num único `.exe`
