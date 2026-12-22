# Autoriza o canal Engenharia Invisivel e grava os 3 segredos no GitHub. Nenhuma chave aparece na tela.
# Antes: baixe o JSON do cliente OAuth "App para computador" (fica em Downloads como client_secret_....json).
param([string]$Json, [string]$Repo = 'OsvaldoSantana/engenharia-invisivel')
$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12

if (-not (Get-Command gh -ErrorAction SilentlyContinue)) { throw 'Falta o GitHub CLI. Rode: winget install --id GitHub.cli -e   Depois feche e abra o PowerShell e repita.' }
$ErrorActionPreference = 'Continue'   # no PowerShell 5.1, aviso de programa externo viraria erro
gh auth status --hostname github.com *> $null
$logado = $LASTEXITCODE -eq 0
$ErrorActionPreference = 'Stop'
if (-not $logado) { gh auth login --hostname github.com --web --git-protocol https; if ($LASTEXITCODE -ne 0) { throw 'Login do GitHub nao concluido.' } }

if (-not $Json) {
  $pasta = Join-Path $HOME 'Downloads'
  $achado = Get-ChildItem -Path $pasta -Filter 'client_secret*.json' -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 1
  if (-not $achado) { throw "Nao achei client_secret*.json em $pasta." }
  $Json = $achado.FullName
}
$cliente = (Get-Content -Raw -Path $Json | ConvertFrom-Json).installed
if (-not $cliente) { throw 'O JSON nao e de um cliente do tipo "App para computador".' }

function Aleatorio { $b = New-Object byte[] 48; [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($b); [Convert]::ToBase64String($b).Replace('+', '-').Replace('/', '_').TrimEnd('=') }
$verificador = Aleatorio; $estado = Aleatorio
$sha = [Security.Cryptography.SHA256]::Create().ComputeHash([Text.Encoding]::ASCII.GetBytes($verificador))
$desafio = [Convert]::ToBase64String($sha).Replace('+', '-').Replace('/', '_').TrimEnd('=')

$ouvinte = New-Object Net.Sockets.TcpListener([Net.IPAddress]::Loopback, 0); $ouvinte.Start()
try {
  $volta = "http://127.0.0.1:$($ouvinte.LocalEndpoint.Port)"
  $escopos = 'https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly https://www.googleapis.com/auth/yt-analytics.readonly'
  $campos = [ordered]@{ client_id = $cliente.client_id; redirect_uri = $volta; response_type = 'code'; scope = $escopos; access_type = 'offline'; prompt = 'consent select_account'; state = $estado; code_challenge = $desafio; code_challenge_method = 'S256' }
  $url = 'https://accounts.google.com/o/oauth2/v2/auth?' + (($campos.GetEnumerator() | ForEach-Object { $_.Key + '=' + [Uri]::EscapeDataString($_.Value) }) -join '&')
  Write-Host 'Abrindo o navegador. Escolha a conta e, na lista, o canal Engenharia Invisivel.'
  if ($env:EI_TESTE) { Write-Host "URL $url" } else { Start-Process $url }
  $codigo = $null; $limite = (Get-Date).AddMinutes(10)
  while (-not $codigo) {
    while (-not $ouvinte.Pending()) { if ((Get-Date) -gt $limite) { throw 'Passaram 10 minutos sem autorizacao. Rode de novo.' }; Start-Sleep -Milliseconds 200 }
    $c = $ouvinte.AcceptTcpClient(); $c.ReceiveTimeout = 5000; $s = $c.GetStream()
    try { $linha = (New-Object IO.StreamReader($s)).ReadLine() } catch { $linha = '' }
    $q = @{}
    if ($linha -match '^GET /\?(\S+) ') { foreach ($par in $Matches[1].Split('&')) { $kv = $par.Split('=', 2); $q[$kv[0]] = [Uri]::UnescapeDataString($kv[1]) } }
    $b = [Text.Encoding]::ASCII.GetBytes("HTTP/1.1 200 OK`r`nContent-Type: text/html`r`nConnection: close`r`n`r`n<h2>Pronto. Pode voltar ao PowerShell.</h2>")
    try { $s.Write($b, 0, $b.Length) } catch { }
    $c.Close()
    if ($q['state'] -eq $estado) { if ($q['error']) { throw "Autorizacao negada: $($q['error'])" }; $codigo = $q['code'] }
  }
} finally { $ouvinte.Stop() }

$token = if ($env:EI_TESTE) { $env:EI_TESTE } else { 'https://oauth2.googleapis.com' }
$api = if ($env:EI_TESTE) { $env:EI_TESTE } else { 'https://www.googleapis.com' }
$t = Invoke-RestMethod -Method Post -Uri "$token/token" -Body @{ client_id = $cliente.client_id; client_secret = $cliente.client_secret; code = $codigo; code_verifier = $verificador; grant_type = 'authorization_code'; redirect_uri = $volta }
if (-not $t.refresh_token) { throw 'O Google nao devolveu a autorizacao permanente. Rode de novo.' }
$r = Invoke-RestMethod -Uri "$api/youtube/v3/channels?part=id&mine=true" -Headers @{ Authorization = "Bearer $($t.access_token)" }
$id = @($r.items)[0].id
if ($id -ne 'UC6r1dZH9XHMfOVI7RjZqB2g') { throw "Voce autorizou outro canal ($id). Rode de novo e escolha Engenharia Invisivel." }

$segredos = [ordered]@{ YT_CLIENT_ID = $cliente.client_id; YT_CLIENT_SECRET = $cliente.client_secret; YT_REFRESH_TOKEN = $t.refresh_token }
foreach ($n in $segredos.Keys) { $segredos[$n] | gh secret set $n -R $Repo; if ($LASTEXITCODE -ne 0) { throw "O GitHub recusou o segredo $n." } }
Remove-Item -Path $Json
Write-Host 'Tudo certo: canal autorizado, segredos gravados e JSON apagado. Avise o Claude.' -ForegroundColor Green
