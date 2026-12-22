# Patch Bahasa Indonesia - Altered Beast (PS2, Europe, SLES-53024)
# Letakkan skrip ini satu folder dengan file ISO milik Anda sendiri, lalu jalankan:
#   powershell -ExecutionPolicy Bypass -File .\pasang_indonesia.ps1
# ISO asli tidak diubah. Hasilnya: "Altered Beast (IDN).iso"
$ErrorActionPreference = 'Stop'
$semua = @(Get-ChildItem -LiteralPath $PSScriptRoot -Filter *.iso | Where-Object { $_.Name -notlike '*(IDN)*' })
if ($semua.Count -ne 1) { Write-Host "Harus ada tepat satu ISO asli di folder ini (ditemukan $($semua.Count))."; return }
$asli = $semua[0]
$baru = Join-Path $PSScriptRoot 'Altered Beast (IDN).iso'

#DAFTAR#

function Buka($teks) {
    $masuk = New-Object System.IO.MemoryStream(,[System.Convert]::FromBase64String($teks))
    $gz = New-Object System.IO.Compression.GZipStream($masuk, [System.IO.Compression.CompressionMode]::Decompress)
    $keluar = New-Object System.IO.MemoryStream
    $gz.CopyTo($keluar)
    $gz.Close()
    return ,$keluar.ToArray()
}
foreach ($d in $daftar) { $d.Posisi = New-Object System.Collections.Generic.List[long] }

Write-Host "Menyalin $($asli.Name) ..."
Copy-Item -LiteralPath $asli.FullName -Destination $baru -Force
Set-ItemProperty -LiteralPath $baru -Name IsReadOnly -Value $false

Write-Host 'Mencari data di dalam ISO (bisa beberapa menit) ...'
$sha = [System.Security.Cryptography.SHA256]::Create()
$fs = [System.IO.File]::Open($baru, 'Open', 'ReadWrite')
$buf = New-Object byte[] (4MB)
$lengkap = $false
try {
    $awal = [long]0
    while ($awal -lt $fs.Length) {
        $fs.Position = $awal
        $n = $fs.Read($buf, 0, $buf.Length)
        if ($n -le 0) { break }
        # File di ISO selalu mulai di kelipatan 2048 byte
        for ($i = 0; $i -lt $n; $i += 2048) {
            foreach ($d in $daftar) {
                if ($buf[$i] -eq $d.B0 -and $buf[$i+1] -eq $d.B1 -and $buf[$i+2] -eq $d.B2 -and $buf[$i+3] -eq $d.B3) {
                    $cek = New-Object byte[] $d.Size
                    $fs.Position = $awal + $i
                    $m = $fs.Read($cek, 0, $cek.Length)
                    $hash = [System.BitConverter]::ToString($sha.ComputeHash($cek)).Replace('-', '')
                    if ($m -eq $cek.Length -and $hash -eq $d.Hash) { $d.Posisi.Add($awal + $i) }
                }
            }
        }
        $awal += $n
    }
    $lengkap = @($daftar | Where-Object { $_.Posisi.Count -eq 0 }).Count -eq 0
    if ($lengkap) {
        foreach ($d in $daftar) {
            # Format: [posisi 4 byte][panjang 4 byte][byte baru] berulang
            $p = Buka $d.Data
            foreach ($dasar in $d.Posisi) {
                $i = 0
                while ($i -lt $p.Length) {
                    $off = [System.BitConverter]::ToInt32($p, $i)
                    $len = [System.BitConverter]::ToInt32($p, $i + 4)
                    $fs.Position = $dasar + $off
                    $fs.Write($p, $i + 8, $len)
                    $i += 8 + $len
                }
            }
        }
    }
}
finally { $fs.Close() }

if ($lengkap) {
    Write-Host "BERHASIL: $baru"
} else {
    Remove-Item -LiteralPath $baru
    Write-Host 'GAGAL: versi ISO tidak cocok. ISO asli tetap aman.'
}
