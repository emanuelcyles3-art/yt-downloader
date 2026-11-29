@echo off
chcp 65001 >nul
title Gerando executavel...

echo ============================================
echo   YouTube Downloader - Gerar .exe
echo ============================================
echo.

echo [1/3] Instalando dependencias...
python -m pip install -r requirements.txt
if errorlevel 1 goto erro

echo.
echo [2/3] Verificando o ffmpeg...
where ffmpeg >nul 2>nul
if errorlevel 1 (
    echo ⚠  ffmpeg nao encontrado no PATH.
    echo    O app vai funcionar, mas 1080p e MP3/M4A nao vao funcionar.
    echo    Instale o ffmpeg antes de gerar o .exe.
) else (
    echo ✓  ffmpeg encontrado!
)

echo.
echo [3/3] Gerando executavel com PyInstaller...
python -m PyInstaller --noconfirm --onefile --windowed --name "YouTubeDownloader" app.py
if errorlevel 1 goto erro

echo.
echo ============================================
echo   CONCLUIDO!
echo   O executavel esta em: dist\YouTubeDownloader.exe
echo ============================================
pause
exit /b 0

:erro
echo.
echo ERRO ao gerar o executavel.
pause
exit /b 1
