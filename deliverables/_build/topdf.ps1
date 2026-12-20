param([string]$Doc)
$w = New-Object -ComObject Word.Application
$w.Visible = $false; $w.DisplayAlerts = 0
"started"
try {
  $p = (Resolve-Path $Doc).Path
  $d = $w.Documents.Open($p, $false, $false, $false)
  "opened"
  foreach ($t in $d.TablesOfContents) { $t.Update() }
  if ($d.TablesOfContents.Count) { $d.Save(); "toc saved" }
  $dir = Join-Path $PSScriptRoot "pdf"
  New-Item -ItemType Directory -Force $dir | Out-Null
  $d.ExportAsFixedFormat((Join-Path $dir ([IO.Path]::GetFileNameWithoutExtension($p) + ".pdf")), 17)
  "exported pages=" + $d.ComputeStatistics(2)
  $d.Close($false)
} finally { $w.Quit() }
