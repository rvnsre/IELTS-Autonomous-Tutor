$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (-not (Get-Command python -ErrorAction SilentlyContinue) -and -not (Get-Command py -ErrorAction SilentlyContinue)) {
  winget install --id Python.Python.3.12 -e --accept-package-agreements --accept-source-agreements
  $env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
}
if (Get-Command py -ErrorAction SilentlyContinue) { $python='py'; $prefix=@('-3') } else { $python='python'; $prefix=@() }
& $python @prefix -c "import sys; assert sys.version_info >= (3,10)"
if ($LASTEXITCODE -ne 0) { throw 'Python 3.10+ required' }
& $python @prefix -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'Tests failed' }
if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
  Write-Host 'Ollama not found. Starting free offline practice. Install Ollama from https://ollama.com/download for AI mode.'
  & $python @prefix trainer.py
} else {
  & ollama pull qwen2.5:3b
  if ($LASTEXITCODE -eq 0) { & $python @prefix tutor.py } else { & $python @prefix trainer.py }
}
