@echo off
echo === Football Statistics - Build ===
echo.

echo [1/2] Instalando dependencias...
pip install -r requirements.txt
pip install pyinstaller
echo.

echo [2/2] Empaquetando con PyInstaller...
pyinstaller --clean football-stats.spec
echo.

echo Listo. Ejecutable en: dist\FootballStatistics\FootballStatistics.exe
pause
