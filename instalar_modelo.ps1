# Script auxiliar: mueve el modelo descargado a la carpeta models/
$origen = "$env:USERPROFILE\Downloads\cnn_fer2013.h5"
$destino = "C:\Users\juanp\Documents\workspace\deteccion_emociones\models\cnn_fer2013.h5"

if (-not (Test-Path $origen)) {
    Write-Host "ERROR: No encuentro el modelo en $origen" -ForegroundColor Red
    Write-Host "Verifica que descargaste cnn_fer2013.h5 desde Drive a tu carpeta Descargas." -ForegroundColor Yellow
    exit 1
}

$tamano = (Get-Item $origen).Length / 1MB
Write-Host "Modelo encontrado: $origen ($([math]::Round($tamano, 1)) MB)" -ForegroundColor Green

Move-Item -Path $origen -Destination $destino -Force
Write-Host "Movido a: $destino" -ForegroundColor Green
Write-Host ""
Write-Host "Listo. Ahora ejecuta:" -ForegroundColor Cyan
Write-Host "  python main.py" -ForegroundColor White
