cd "C:\Users\gcfer\Desktop\Amontuante\ProjetoInterdisciplinar"
.\venv\Scripts\python.exe -m waitress --host=127.0.0.1 --port=8082 backend.app:app

cloudflared tunnel --protocol http2 --url http://127.0.0.1:8082