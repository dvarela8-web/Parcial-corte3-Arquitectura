$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$credentials = Get-Content (Join-Path $projectRoot '.secrets/equipo.json') -Raw | ConvertFrom-Json
$entries = Get-Content (Join-Path $projectRoot 'datos/indice.json') -Raw | ConvertFrom-Json
$requestHeaders = @{ Authorization = ('Bearer ' + $credentials.token) }
$entries | ForEach-Object -Parallel {
    $record = $_
    $recordPath = Join-Path $using:projectRoot ('datos/' + $record.id + '.json')
    if (!(Test-Path -LiteralPath $recordPath)) {
        Invoke-WebRequest ('https://labs.proyectoasur.org/api/clinica/historias/' + $record.id) -Headers $using:requestHeaders -OutFile ($recordPath + '.part') -TimeoutSec 120
        Move-Item -LiteralPath ($recordPath + '.part') -Destination $recordPath
    }
    if ($record.escaneada) {
        $imagePath = Join-Path $using:projectRoot ('datos/' + $record.id + '.png')
        if (!(Test-Path -LiteralPath $imagePath)) {
            Invoke-WebRequest ('https://labs.proyectoasur.org/api/clinica/historias/' + $record.id + '/imagen') -Headers $using:requestHeaders -OutFile ($imagePath + '.part') -TimeoutSec 180
            Move-Item -LiteralPath ($imagePath + '.part') -Destination $imagePath
        }
    }
    'Descargado ' + $record.id
} -ThrottleLimit 4
