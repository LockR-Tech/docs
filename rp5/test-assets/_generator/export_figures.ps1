param([string]$unitXls, [string]$reportXlsx, [string]$outDir)
# Render the statistics tables of the two workbooks as PNG (figures 4.1 and 4.2 of the test document).
$ErrorActionPreference = 'Stop'
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false

function Snap($ws, $addr, $png) {
  $rng = $ws.Range($addr)
  $w = $rng.Width; $h = $rng.Height
  for ($try = 1; $try -le 5; $try++) {
    try {
      $rng.CopyPicture(1, 2) | Out-Null
      Start-Sleep -Milliseconds 350
      $co = $ws.ChartObjects().Add(0, 0, $w, $h)
      $co.Activate() | Out-Null
      $co.Chart.ChartArea.Format.Line.Visible = 0
      $co.Chart.Paste() | Out-Null
      Start-Sleep -Milliseconds 350
      $co.Chart.Export($png, 'PNG') | Out-Null
      $co.Delete()
      if ((Get-Item $png).Length -gt 20000) { return }
    } catch {
      if ($co) { try { $co.Delete() } catch {} }
      if ($try -eq 5) { throw }
    }
    Start-Sleep -Milliseconds 700
  }
  throw "Snap produced an empty image for $png"
}

function LastRow($ws, $col, $text) {
  $f = $ws.Columns($col).Find($text)
  return $f.Row
}

$wb = $xl.Workbooks.Open($unitXls, 0, $true)
$ws = $wb.Worksheets.Item('Statistics')
$r = LastRow $ws 2 'Boundary case'
$maxChartRow = $r
for ($ci = 1; $ci -le $ws.ChartObjects().Count; $ci++) {
  $br = $ws.ChartObjects($ci).BottomRightCell.Row
  if ($br -gt $maxChartRow) { $maxChartRow = $br }
}
Snap $ws "A2:I$maxChartRow" (Join-Path $outDir 'unit_test_statistics.png')
$wb.Close($false)

$wb = $xl.Workbooks.Open($reportXlsx, 0, $true)
$ws = $wb.Worksheets.Item('Test Statistics')
$r3 = $ws.Columns(2).Find('Round 3')
if ($r3) { $r = $r3.Row } else { $r = LastRow $ws 3 'Test successful coverage' }
Snap $ws "B1:H$r" (Join-Path $outDir 'test_statistics.png')
$wb.Close($false)
$xl.Quit()
'ok'
