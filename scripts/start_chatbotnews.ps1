$ErrorActionPreference = "Stop"
$repo = "c:\Users\FABIO\Desktop\PROJETOS\NEWS"

Start-Process -WindowStyle Normal -WorkingDirectory $repo -FilePath "powershell.exe" -ArgumentList "-NoExit", "-Command", "Set-Location '$repo'; & .\.venv\Scripts\Activate.ps1; python -m uvicorn main:app --reload --port 8000"

Start-Process -WindowStyle Normal -WorkingDirectory $repo -FilePath "powershell.exe" -ArgumentList "-NoExit", "-Command", "Set-Location '$repo'; npm run start:wpp"

Start-Sleep -Seconds 2
Start-Process "http://127.0.0.1:8000/"
