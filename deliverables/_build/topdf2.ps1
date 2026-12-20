param([string]$Doc,[string]$Out)
$w = New-Object -ComObject Word.Application
$w.Visible = $false; $w.DisplayAlerts = 0
"pid-check printer=[" + $w.ActivePrinter + "] version=" + $w.Version
try {
  $d = $w.Documents.Open((Resolve-Path $Doc).Path, $false, $true, $false); "opened"
  $d.SaveAs2([string]$Out, 17); "saved pdf"
  $d.Close($false)
} finally { $w.Quit() }
