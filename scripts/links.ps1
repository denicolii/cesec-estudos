$ErrorActionPreference = "SilentlyContinue"
$ip = (Get-NetIPAddress -AddressFamily IPv4 |
    Where-Object {
        $_.InterfaceAlias -notmatch 'Loopback' -and
        $_.IPAddress -notlike '169.254*' -and
        $_.IPAddress -notlike '172.17.*'
    } |
    Select-Object -First 1).IPAddress
if ($ip) {
    Write-Host "    LINK NO CELULAR:     http://${ip}:8010" -ForegroundColor Cyan
} else {
    Write-Host "    (Nao encontrei o IP da rede. Use ipconfig para descobrir.)" -ForegroundColor Yellow
}
