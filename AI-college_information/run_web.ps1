$pythonExe = "$env:LOCALAPPDATA\Python\bin\python.exe"
if (-not (Test-Path $pythonExe)) {
    $pythonExe = "python"
}

Write-Host "🚀 Launching AI College Information Assistant Web App..." -ForegroundColor Cyan
& $pythonExe -m streamlit run app_streamlit.py
