# Football Statistics

Aplicación de escritorio para gestión y análisis de estadísticas futbolísticas con predicciones probabilísticas usando distribución de Poisson.

## Características

- **Gestión de datos**: ligas, equipos y partidos con CRUD completo
- **Estadísticas por equipo**: promedios, porcentajes de victoria, puntos por partido
- **Comparación cara a cara**: dos equipos enfrentados con métricas por rol (local/visitante)
- **Predicciones Poisson**: goles, GX (goles esperados), corners, tarjetas y faltas con probabilidades Over/Under, ambos anotan, marcador más probable
- **Importación masiva**: carga de partidos desde archivos Excel (.xlsx)

## Requisitos

- Python 3.10 o superior
- Windows 10/11 (probado), Linux y macOS deberían funcionar

## Ejecutar desde código fuente

```bash
git clone https://github.com/tu-usuario/FootballStatistics.git
cd FootballStatistics
python -m venv .venv
```

En Windows:
```
.venv\Scripts\activate
```

En Linux/macOS:
```
source .venv/bin/activate
```

```bash
pip install -r requirements.txt
python main.py
```

La base de datos se crea automáticamente en `%APPDATA%/FootballStatistics/football_stats.db` al primer inicio.

## Formato Excel para importación

| Liga | Local | Visitante | Fecha | Goles Local | Goles Visitante | Corners Local | Corners Visitante | Tarjetas Local | Tarjetas Visitante | Faltas Local | Faltas Visitante | GX Local | GX Visitante |
|------|-------|-----------|-------|------------|----------------|--------------|------------------|---------------|------------------|-------------|-----------------|----------|-------------|
| La Liga | Barcelona | Real Madrid | 2026-03-15 | 2 | 1 | 6 | 4 | 3 | 2 | 12 | 14 | 1.65 | 1.10 |

- Las **ligas y equipos** se crean automáticamente si no existen en la base de datos
- Las columnas numéricas (goles, corners, tarjetas, faltas) aceptan enteros >= 0
- **GX** (goles esperados) acepta decimales, por ejemplo 1.65
- La fecha se recomienda en formato YYYY-MM-DD
- Los **partidos duplicados** (misma liga + local + visitante + fecha, ya existentes en la BD o repetidos dentro del mismo archivo) se detectan y se excluyen de la importación

## Empaquetar ejecutable

### Opción manual

```bash
pip install pyinstaller
pyinstaller --clean football-stats.spec
```

### Opción automática (Windows)

Ejecutar `build.bat` desde la raíz del proyecto.

El ejecutable se genera en `dist/FootballStatistics/FootballStatistics.exe`. Se distribuye copiando toda la carpeta `dist/FootballStatistics/` al ordenador destino.

## Estructura del proyecto

```
FootballStatistics/
  main.py                    # Entry point
  requirements.txt           # Dependencias
  football-stats.spec        # Configuración PyInstaller
  build.bat                  # Script de empaquetado
  database/
    conexion.py              # Conexión SQLite + migraciones
    esquema.sql              # Esquema de la BD
  models/
    liga.py                  # Modelo Liga
    equipo.py                # Modelo Equipo
    partido.py               # Modelo Partido + importación Excel
  controllers/
    estadisticas.py          # Estadísticas + predicciones Poisson
  views/
    main_window.py           # Ventana principal + navegación
    panel_ligas.py           # CRUD de ligas
    panel_equipos.py         # CRUD de equipos
    panel_partidos.py        # CRUD de partidos + importar Excel
    panel_stats.py           # Estadísticas + gráficos
    panel_comparacion.py     # Comparación cara a cara
    dialogo_importar.py      # Diálogo de importación desde Excel
  resources/
    styles.qss               # Estilos globales de la interfaz
```

## Datos de la aplicación

La base de datos (con los partidos, ligas y equipos que agregues) se almacena en:

- **Windows**: `%APPDATA%\FootballStatistics\football_stats.db`
- **Linux/macOS**: `~/.local/share/FootballStatistics/football_stats.db`

## Dependencias

| Paquete | Versión |
|---------|---------|
| PySide6 | >= 6.8 |
| matplotlib | >= 3.9 |
| pandas | >= 2.2 |
| openpyxl | >= 3.1 |

## Licencia

MIT
