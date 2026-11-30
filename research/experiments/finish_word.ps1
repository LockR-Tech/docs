# Updates the table of contents and fields of the report in Word and exports a PDF next to it.
#   powershell -ExecutionPolicy Bypass -File finish_word.ps1 <full path of the .docx>
param([string]$docx)
$pdf = [System.IO.Path]::ChangeExtension($docx, '.pdf')
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
  $d = $word.Documents.Open($docx, $false, $false)
  foreach ($t in $d.TablesOfContents) { $t.Update() | Out-Null }
  foreach ($name in 'TOC 1', 'TOC 2', 'TOC 3') {
    $st = $d.Styles.Item($name)
    $st.ParagraphFormat.SpaceAfter = 0
    $st.ParagraphFormat.SpaceBefore = 0
    $st.ParagraphFormat.LineSpacingRule = 0
  }
  $d.Fields.Update() | Out-Null
  foreach ($t in $d.TablesOfContents) { $t.Update() | Out-Null }
  $d.Save()
  $d.SaveAs([ref]$pdf, [ref]17)
  "pages: " + $d.ComputeStatistics(2)
  $d.Close($false)
} finally { $word.Quit() }
