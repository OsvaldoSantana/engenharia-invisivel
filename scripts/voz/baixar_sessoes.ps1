# Baixa só os trechos de áudio listados no manifesto (sessões da Câmara, licença CC BY 4.0).
# Roda no PC do titular, porque o YouTube bloqueia servidores. Uso:
#   powershell -ExecutionPolicy Bypass -File scripts\voz\baixar_sessoes.ps1 -Manifesto dados\voz\manifesto_pe.json -Saida C:\dev\ei-voz\pe
param(
  [Parameter(Mandatory = $true)][string]$Manifesto,
  [Parameter(Mandatory = $true)][string]$Saida
)
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force -Path $Saida | Out-Null
$m = Get-Content $Manifesto -Raw -Encoding UTF8 | ConvertFrom-Json
$i = 0
foreach ($t in $m.itens) {
  $i++
  $nome = '{0}_{1:D4}' -f $m.uf, $i
  if (Test-Path (Join-Path $Saida "$nome.opus")) { continue }
  $ini = [TimeSpan]::FromSeconds($t.inicio_s).ToString('hh\:mm\:ss')
  $fim = [TimeSpan]::FromSeconds($t.fim_s).ToString('hh\:mm\:ss')
  Write-Host "[$i/$($m.itens.Count)] $($t.deputado) $ini-$fim"
  yt-dlp --no-warnings -q -f bestaudio --download-sections "*$ini-$fim" -x --audio-format opus `
         -o (Join-Path $Saida "$nome.%(ext)s") $t.video
  if ($LASTEXITCODE -ne 0) { Write-Warning "falhou: $nome"; continue }
  @{ arquivo = "$nome.opus"; deputado = $t.deputado; uf = $m.uf; evento = $t.evento; video = $t.video;
     inicio_s = $t.inicio_s; fim_s = $t.fim_s } | ConvertTo-Json -Compress |
     Add-Content -Path (Join-Path $Saida 'baixados.jsonl') -Encoding UTF8
  Start-Sleep -Seconds 4
}
Write-Host "Pronto: $Saida"
