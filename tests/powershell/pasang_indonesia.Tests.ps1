$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "../..")
$installer = Join-Path $repoRoot "pasang_indonesia.ps1"

Describe "pasang_indonesia.ps1" {
    It "parses without syntax errors" {
        $tokens = $null
        $errors = $null
        [System.Management.Automation.Language.Parser]::ParseFile(
            $installer,
            [ref]$tokens,
            [ref]$errors
        ) | Out-Null

        $errors.Count | Should -Be 0
    }

    It "rejects a directory with no source ISO" {
        $temp = Join-Path ([System.IO.Path]::GetTempPath()) ([System.Guid]::NewGuid().ToString())
        New-Item -ItemType Directory -Path $temp | Out-Null

        try {
            Copy-Item -LiteralPath $installer -Destination $temp
            $output = & (Join-Path $temp "pasang_indonesia.ps1") 6>&1 | Out-String

            $output | Should -Match "tepat satu ISO asli"
            Get-ChildItem -LiteralPath $temp -Filter "*.iso" | Should -BeNullOrEmpty
        }
        finally {
            Remove-Item -LiteralPath $temp -Recurse -Force
        }
    }

    It "keeps the source ISO unchanged and removes output on a synthetic mismatch" {
        $temp = Join-Path ([System.IO.Path]::GetTempPath()) ([System.Guid]::NewGuid().ToString())
        New-Item -ItemType Directory -Path $temp | Out-Null

        try {
            Copy-Item -LiteralPath $installer -Destination $temp
            $source = Join-Path $temp "synthetic.iso"
            [System.IO.File]::WriteAllBytes(
                $source,
                [byte[]]::new(2MB)
            )
            $before = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash

            $output = & (Join-Path $temp "pasang_indonesia.ps1") 6>&1 | Out-String
            $after = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
            $patched = Join-Path $temp "Altered Beast (IDN).iso"

            $output | Should -Match "GAGAL"
            $after | Should -Be $before
            Test-Path -LiteralPath $patched | Should -BeFalse
        }
        finally {
            Remove-Item -LiteralPath $temp -Recurse -Force
        }
    }
}
