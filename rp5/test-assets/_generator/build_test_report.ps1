param([string]$base, [string]$json, [string]$out)
# Rebuild Report5_Test Report (Test Cases, Test Statistics, one sheet per user requirement UCxx) from r5data.json.
# $base is the current workbook: its first module sheet (after 'Test Statistics') is the format template.
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'ole_retry.ps1')
function SetV($rng, $val) { try { [void]$rng.GetType().InvokeMember('Value2', [Reflection.BindingFlags]::SetProperty, $null, $rng, @(,$val)) } catch { throw "SetV failed at $($rng.Worksheet.Name)!$($rng.Address(0,0)) : $($_.Exception.InnerException.Message)" } }
function SetBlock($rng, [object[,]]$a) {
  # Excel refuses array writes holding strings longer than ~900 characters: write those cells one by one
  $long = New-Object System.Collections.ArrayList
  for ($i = 0; $i -le $a.GetUpperBound(0); $i++) { for ($j = 0; $j -le $a.GetUpperBound(1); $j++) {
    if ($a[$i, $j] -is [string] -and $a[$i, $j].Length -gt 900) { [void]$long.Add(@($i, $j, $a[$i, $j])); $a[$i, $j] = $null } } }
  SetV $rng $a
  foreach ($x in $long) { SetV $rng.Cells.Item($x[0] + 1, $x[1] + 1) $x[2] }
}
function GetV($rng) { return $rng.GetType().InvokeMember('Value2', [Reflection.BindingFlags]::GetProperty, $null, $rng, $null) }
$d = Get-Content -Raw -Encoding UTF8 $json | ConvertFrom-Json
$p = $d.project
$xl = New-Object -ComObject Excel.Application
$xl.DisplayAlerts = $false
$wb = $xl.Workbooks.Open($base)
$xl.ScreenUpdating = $false
$wb.SaveAs($out, 51)
try {
  $xl.Calculation = -4135
  $mods = @($d.modules); $nm = $mods.Count

  # ---------------------------------------------------------------- template = first old module sheet
  $stIdx = $wb.Worksheets.Item('Test Statistics').Index
  $old = @(); for ($k = $stIdx + 1; $k -le $wb.Worksheets.Count; $k++) { $old += $wb.Worksheets.Item($k).Name }
  $wb.Worksheets.Item($old[0]).Copy([Type]::Missing, $wb.Worksheets.Item($wb.Worksheets.Count))
  $tpl = $wb.Worksheets.Item($wb.Worksheets.Count); $tpl.Name = 'TPL'
  foreach ($n in $old) { $wb.Worksheets.Item($n).Delete() }
  $tpl.Range('A13:O1000').Clear() | Out-Null
  $tpl.Range('A12:O12').ClearContents() | Out-Null

  # ---------------------------------------------------------------- UC sheets
  $last = $tpl
  foreach ($m in $mods) {
    $tpl.Copy([Type]::Missing, $last)
    $ws = $wb.Worksheets.Item($last.Index + 1); $last = $ws
    $ws.Name = $m.sheet
    $cases = @($m.cases); $n = $cases.Count
    SetV $ws.Range('B2') ([string]$m.name)
    SetV $ws.Range('B3') ("Flow: $($m.flow). $($m.req) (Actor: $($m.actors))")
    SetV $ws.Range('A11') ("$($m.name) (flow: $($m.flow))")
    if ($n -gt 1) { $ws.Rows(12).Copy($ws.Range("A13:A$(11 + $n)").EntireRow) | Out-Null }
    $a = New-Object 'object[,]' $n, 15
    for ($i = 0; $i -lt $n; $i++) {
      $t = $cases[$i]
      $vals = @([string]$t.id, [string]$t.desc, [string]$t.proc, [string]$t.exp, [string]$t.pre, [string]$t.res)
      for ($k = 0; $k -lt 6; $k++) { $a[$i, $k] = $vals[$k] }
      if ($t.date) { $a[$i, 6] = [double]$t.date }
      if ($t.tester) { $a[$i, 7] = [string]$t.tester }
      $note = [string]$t.note
      if ($note) { $note = "$note " }
      $a[$i, 14] = "$($note)(Module: $($t.module), former ID $($t.old))"
    }
    SetBlock $ws.Range("A12:O$(11 + $n)") $a
    foreach ($pair in @(@(6, 'F'), @(7, 'I'), @(8, 'L'))) {
      $row = $pair[0]; $col = $pair[1]
      foreach ($k in 2..5) { $ws.Cells.Item($row, $k).Formula = "=COUNTIF(`$$($col)12:`$$($col)998,$([char](64 + $k))5)" }
    }
    $rng = $ws.Range("A12:O$(11 + $n)")
    $rng.WrapText = $true; $rng.VerticalAlignment = -4160; $rng.Font.Italic = $false; $rng.Font.ColorIndex = 1
    $ws.Range("G12:G$(11 + $n)").NumberFormat = 'dd/mm/yyyy'
    $rng.EntireRow.AutoFit() | Out-Null
    for ($r = 12; $r -le 11 + $n; $r++) { $ws.Rows($r).RowHeight = [Math]::Min(409, $ws.Rows($r).RowHeight + 8) }
    $ws.Rows(3).RowHeight = 45
  }
  $tpl.Delete()

  # ---------------------------------------------------------------- Test Cases list (rows 9..)
  $tc = $wb.Worksheets.Item('Test Cases')
  $lastOld = 8; while ((GetV $tc.Cells.Item($lastOld + 1, 2)) -ne $null) { $lastOld++ }
  $nOld = $lastOld - 8
  $tc.Range("A9:F$lastOld").Hyperlinks.Delete()
  if ($nm -lt $nOld) { $tc.Range("A$(9 + $nm):A$lastOld").EntireRow.Delete() | Out-Null }
  elseif ($nm -gt $nOld) { $tc.Range("A$($lastOld):A$($lastOld + $nm - $nOld - 1)").EntireRow.Insert() | Out-Null }
  $tc.Range("B9:F$(8 + $nm)").ClearContents() | Out-Null
  SetV $tc.Cells.Item(8, 3) ('User Requirement')
  for ($i = 0; $i -lt $nm; $i++) {
    $m = $mods[$i]; $r = 9 + $i
    SetV $tc.Cells.Item($r, 2) ([double]($i + 1))
    SetV $tc.Cells.Item($r, 3) ([string]$m.name)
    SetV $tc.Cells.Item($r, 4) ([string]$m.sheet)
    $tc.Hyperlinks.Add($tc.Cells.Item($r, 4), '', "'" + $m.sheet + "'!A1", '', [string]$m.sheet) | Out-Null
    SetV $tc.Cells.Item($r, 5) ("Flow: $($m.flow). $($m.req) (Actor: $($m.actors))")
    SetV $tc.Cells.Item($r, 6) ([string]$m.pre)
  }
  $lst = $tc.Range("B9:F$(8 + $nm)"); $lst.WrapText = $true; $lst.VerticalAlignment = -4160
  foreach ($col in 'C', 'E', 'F') { $f = $tc.Range("$($col)9:$col$(8 + $nm)").Font; $f.Underline = -4142; $f.ColorIndex = 1 }
  $lst.EntireRow.AutoFit() | Out-Null
  for ($r = 9; $r -le 8 + $nm; $r++) { $tc.Rows($r).RowHeight = [Math]::Min(409, $tc.Rows($r).RowHeight + 8) }

  # ---------------------------------------------------------------- Test Statistics (data rows from 11)
  $st = $wb.Worksheets.Item('Test Statistics')
  $subOld = 11; while ([string](GetV $st.Cells.Item($subOld, 3)) -ne 'Sub total' -and $subOld -lt 500) { $subOld++ }
  $nOld = $subOld - 2 - 10
  if ($nm -lt $nOld) { $st.Range("A$(11 + $nm):A$(10 + $nOld)").EntireRow.Delete() | Out-Null }
  elseif ($nm -gt $nOld) { $st.Range("A$(10 + $nOld):A$(10 + $nm - 1)").EntireRow.Insert() | Out-Null; $st.Rows(11).Copy($st.Range("A12:A$(10 + $nm)").EntireRow) | Out-Null }
  $st.Range('C5').Formula = '=C4&"_"&"Test Report"&"_"&"v' + $p.version + '"'
  SetV $st.Range('C6') ("Release 1 is tested on the four main flows (drone delivery, locker rental and parcel sending, incident reporting, maintenance) through $nm user requirements (use cases) of Report 3.")
  $st.Range('C6').WrapText = $true; $st.Rows(6).RowHeight = 34
  for ($i = 0; $i -lt $nm; $i++) {
    $m = $mods[$i]; $r = 11 + $i; $s = "'" + $m.sheet + "'!"
    SetV $st.Cells.Item($r, 2) ([double]($i + 1))
    $st.Cells.Item($r, 3).Formula = "=$($s)B2"
    $st.Cells.Item($r, 4).Formula = "=$($s)B6"
    $st.Cells.Item($r, 5).Formula = "=$($s)C6"
    $st.Cells.Item($r, 6).Formula = "=$($s)D6"
    $st.Cells.Item($r, 7).Formula = "=$($s)E6"
    $st.Cells.Item($r, 8).Formula = "=$($s)B4"
  }
  $sub = 12 + $nm
  foreach ($col in 'D', 'E', 'F', 'G', 'H') { $st.Range("$col$sub").Formula = "=SUM($($col)11:$col$($sub - 1))" }
  $st.Range("E$($sub + 2)").Formula = "=ROUND((D$sub+E$sub)*100/(H$sub-G$sub),2)"
  $st.Range("E$($sub + 3)").Formula = "=ROUND(D$sub*100/(H$sub-G$sub),2)"

  $xl.Calculation = -4105
  $xl.CalculateFull()
  $wb.Worksheets.Item('Cover').Activate()
  $wb.Save()
  "Test Statistics row $($sub): passed=$(GetV $st.Range("D$sub")) failed=$(GetV $st.Range("E$sub")) pending=$(GetV $st.Range("F$sub")) total=$(GetV $st.Range("H$sub")) coverage=$(GetV $st.Range("E$($sub+2)")) success=$(GetV $st.Range("E$($sub+3)"))"
} finally {
  $wb.Close($true); $xl.Quit()
  [System.Runtime.InteropServices.Marshal]::ReleaseComObject($xl) | Out-Null
}
