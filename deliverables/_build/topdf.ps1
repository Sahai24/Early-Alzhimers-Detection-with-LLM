param([string]$Doc,[string]$Name)
$w = New-Object -ComObject Word.Application
$w.Visible = $false; $w.DisplayAlerts = 0
try {
  $d = $w.Documents.Open((Resolve-Path $Doc).Path, $false, $false, $false); "opened"
  if ($d.TablesOfContents.Count) {
    $d.Fields.Update() | Out-Null
    foreach ($t in $d.TablesOfContents) { $t.Update() }
    foreach ($t in $d.TablesOfFigures) { $t.Update() }
    $d.Save(); "toc saved"
  }
  $d.SaveAs2([string](Join-Path $PSScriptRoot ("pdf/" + $Name + ".pdf")), 17); "saved pdf"
  $d.Close($false)
} finally { $w.Quit() }
