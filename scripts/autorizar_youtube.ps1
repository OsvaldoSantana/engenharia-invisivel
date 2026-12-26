# Autoriza o canal Engenharia Invisivel e grava a autorizacao no GitHub, num segredo unico (YT_OAUTH). Nenhuma chave aparece na tela.
# Uso: .\autorizar_youtube.ps1 -Json "C:\caminho\client_secret_....json"   (cliente OAuth "App para computador", so deste canal)
# O caminho e obrigatorio: o script nao procura JSON sozinho, nao apaga nem altera arquivo nenhum.
param([Parameter(Mandatory = $true)][string]$Json)
$ErrorActionPreference = 'Stop'
$Repo = 'OsvaldoSantana/engenharia-invisivel'
$Canal = 'UC6r1dZH9XHMfOVI7RjZqB2g'
if (Test-Path Env:EI_TESTE) { throw 'EI_TESTE esta definido. Feche este PowerShell, abra outro e rode de novo.' }
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12

if (-not (Get-Command gh -ErrorAction SilentlyContinue)) { throw 'Falta o GitHub CLI. Rode: winget install --id GitHub.cli -e   Depois feche e abra o PowerShell e repita.' }
$ErrorActionPreference = 'Continue'   # no PowerShell 5.1, aviso de programa externo viraria erro
gh auth status --hostname github.com *> $null
$logado = $LASTEXITCODE -eq 0
$ErrorActionPreference = 'Stop'
if (-not $logado) { gh auth login --hostname github.com --web --git-protocol https; if ($LASTEXITCODE -ne 0) { throw 'Login do GitHub nao concluido.' } }

if (-not (Test-Path -LiteralPath $Json -PathType Leaf)) { throw "Nao achei o arquivo $Json." }
$cliente = (Get-Content -Raw -LiteralPath $Json | ConvertFrom-Json).installed
if (-not $cliente) { throw 'O JSON nao e de um cliente do tipo "App para computador".' }
Write-Host "Repositorio: $Repo"
Write-Host "Canal esperado: $Canal"
Write-Host "Projeto do Google: $($cliente.project_id)"

function Aleatorio { $b = New-Object byte[] 48; [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($b); [Convert]::ToBase64String($b).Replace('+', '-').Replace('/', '_').TrimEnd('=') }
$verificador = Aleatorio; $estado = Aleatorio
$sha = [Security.Cryptography.SHA256]::Create().ComputeHash([Text.Encoding]::ASCII.GetBytes($verificador))
$desafio = [Convert]::ToBase64String($sha).Replace('+', '-').Replace('/', '_').TrimEnd('=')

$escopos = 'https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly https://www.googleapis.com/auth/yt-analytics.readonly'
$ouvinte = New-Object Net.Sockets.TcpListener([Net.IPAddress]::Loopback, 0); $ouvinte.Start()
try {
  $volta = "http://127.0.0.1:$($ouvinte.LocalEndpoint.Port)"
  $campos = [ordered]@{ client_id = $cliente.client_id; redirect_uri = $volta; response_type = 'code'; scope = $escopos; access_type = 'offline'; prompt = 'consent select_account'; state = $estado; code_challenge = $desafio; code_challenge_method = 'S256' }
  $url = 'https://accounts.google.com/o/oauth2/v2/auth?' + (($campos.GetEnumerator() | ForEach-Object { $_.Key + '=' + [Uri]::EscapeDataString($_.Value) }) -join '&')
  Write-Host 'Abrindo o navegador. Escolha a conta e, na lista, o canal Engenharia Invisivel.'
  Start-Process $url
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

$t = Invoke-RestMethod -Method Post -Uri 'https://oauth2.googleapis.com/token' -Body @{ client_id = $cliente.client_id; client_secret = $cliente.client_secret; code = $codigo; code_verifier = $verificador; grant_type = 'authorization_code'; redirect_uri = $volta }
if (-not $t.refresh_token) { throw 'O Google nao devolveu a autorizacao permanente. Rode de novo.' }
# Na tela do Google da para desmarcar permissoes uma a uma; sem as tres, nada e gravado.
$faltam = @($escopos.Split(' ') | Where-Object { @("$($t.scope)".Split(' ')) -notcontains $_ })
if ($faltam.Count) { throw "Faltou marcar na tela do Google: $($faltam -join ', '). Nada foi gravado. Rode de novo e marque as tres." }
$r = Invoke-RestMethod -Uri "https://www.googleapis.com/youtube/v3/channels?part=id&mine=true" -Headers @{ Authorization = "Bearer $($t.access_token)" }
$id = @($r.items)[0].id
if ($id -cne $Canal) { throw "Voce autorizou outro canal ($id). Nada foi gravado. Rode de novo e escolha Engenharia Invisivel." }

# Um segredo so: o GitHub troca o valor inteiro ou mantem o anterior. Nada e apagado.
$antes = @((gh secret list -R $Repo --json name,updatedAt | ConvertFrom-Json) | Where-Object { $_.name -eq 'YT_OAUTH' })[0]
if ($LASTEXITCODE -ne 0) { throw 'Nao consegui ler a lista de segredos. Nada foi gravado.' }
$valor = @{ YT_CLIENT_ID = $cliente.client_id; YT_CLIENT_SECRET = $cliente.client_secret; YT_REFRESH_TOKEN = $t.refresh_token } | ConvertTo-Json -Compress
$valor | gh secret set YT_OAUTH -R $Repo
if ($LASTEXITCODE -ne 0) { throw 'O GitHub recusou a gravacao. Se ja havia uma autorizacao, ela continua valendo. Rode de novo.' }
$depois = @((gh secret list -R $Repo --json name,updatedAt | ConvertFrom-Json) | Where-Object { $_.name -eq 'YT_OAUTH' })[0]
if ($LASTEXITCODE -ne 0 -or -not $depois) { throw 'Gravei, mas nao consegui confirmar na lista do GitHub. Confira antes de usar.' }
if ($antes -and $antes.updatedAt -eq $depois.updatedAt) { throw 'A data do segredo nao mudou: a gravacao nao foi confirmada. Rode de novo.' }
Write-Host "Tudo certo: canal $id conferido e YT_OAUTH gravado em $Repo. Avise o Claude." -ForegroundColor Green
Write-Host "O JSON continua em $Json. Guarde em lugar seguro ou apague voce mesmo."
