# Checklist antes de subir a GitHub

## Archivos que sí deben subirse

- `README.md`
- `requirements.txt`
- `.env.example`
- `.gitignore`
- `app/streamlit_app.py`
- `app/index.html`
- `app/video_pitch.html`
- `app/*.css`
- `app/main.js`
- `app/assets/img/`
- `app/assets/video/.gitkeep`
- `src/agent_demo/`
- `scripts/`
- `docs/`
- `test_bicho.py`

## Archivos que no deben subirse

Estos ya están cubiertos por `.gitignore`:

- `.env`
- `venv/`
- `.venv/`
- `app.zip`
- `*.mp4`
- `*.mov`
- `*.webm`
- logs y outputs temporales
- carpetas de grabaciones o exports

## Comandos recomendados

```powershell
git init
git add .
git status
```

Antes de hacer commit, revisa que no aparezcan:

- `.env`
- `venv/`
- vídeos pesados
- zips
- claves privadas

Si todo está limpio:

```powershell
git commit -m "Initial commit: AI web scraping agent"
git branch -M main
git remote add origin <URL_DEL_REPOSITORIO>
git push -u origin main
```

## Última revisión

Ejecuta:

```powershell
.\venv\Scripts\python.exe -m py_compile app\streamlit_app.py src\agent_demo\config.py src\agent_demo\intent_compiler.py src\agent_demo\navigation.py src\agent_demo\extractor.py src\agent_demo\notifier.py test_bicho.py
```

Y prueba:

```powershell
.\venv\Scripts\streamlit.exe run app\streamlit_app.py
```
