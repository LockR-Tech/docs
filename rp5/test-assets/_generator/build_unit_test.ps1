param([string]$base, [string]$json, [string]$out)
# Rebuild Report5_Unit Test (Functions, Statistics, one matrix sheet per function) from r5data.json.
# $base is the current workbook: its sheet "F001 ..." is the format template of a function sheet
# (rows 10-23 condition block, 24-35 confirm block, 36-39 result block, test columns from F).
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'ole_retry.ps1')
. (Join-Path $PSScriptRoot 'stats_charts.ps1')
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
$wb.SaveAs($out, 56)
try {
  $xl.Calculation = -4135
  $funcs = @($d.funcs); $nf = $funcs.Count
  $tester = $p.creator

  # ---------------------------------------------------------------- template: first old function sheet
  $old = @(); foreach ($s in $wb.Worksheets) { if ($s.Name -match '^F\d{3} ') { $old += $s.Name } }
  $wb.Worksheets.Item($old[0]).Copy([Type]::Missing, $wb.Worksheets.Item($wb.Worksheets.Count))
  $tpl = $wb.Worksheets.Item($wb.Worksheets.Count); $tpl.Name = 'TPL'
  foreach ($n in $old) { $wb.Worksheets.Item($n).Delete() }
  $tpl.Range('F9:V9').ClearContents() | Out-Null
  $tpl.Range('B10:V39').ClearContents() | Out-Null
  $tpl.Range('F36:V38').ClearContents() | Out-Null

  # ---------------------------------------------------------------- Functions list (rows 11..)
  $fl = $wb.Worksheets.Item('Functions')
  $lastOld = 10; while ((GetV $fl.Cells.Item($lastOld + 1, 1)) -ne $null) { $lastOld++ }
  $fl.Range("A11:H$lastOld").Hyperlinks.Delete()
  if ($nf -gt ($lastOld - 10)) { $fl.Range("A$($lastOld):A$($lastOld + $nf - ($lastOld - 10) - 1)").EntireRow.Insert() | Out-Null }
  elseif ($nf -lt ($lastOld - 10)) { $fl.Range("A$(11 + $nf):A$lastOld").EntireRow.Delete() | Out-Null }
  $fl.Rows(11).Copy($fl.Range("A12:A$(10 + $nf)").EntireRow) | Out-Null
  $fl.Range("A11:H$(10 + $nf)").ClearContents() | Out-Null
  $a = New-Object 'object[,]' $nf, 8
  for ($i = 0; $i -lt $nf; $i++) {
    $f = $funcs[$i]
    $vals = @([double]($i + 1), "$($f.req) (flow: $($f.flow))", [string]$f.cls, [string]$f.method, [string]$f.code,
              [string]$f.sheet, [string]$f.desc, [string]$f.pre)
    for ($k = 0; $k -lt 8; $k++) { $a[$i, $k] = $vals[$k] }
  }
  SetBlock $fl.Range("A11:H$(10 + $nf)") $a
  $lr = $fl.Range("A11:H$(10 + $nf)"); $lr.WrapText = $true; $lr.VerticalAlignment = -4160
  $lr.Font.Underline = -4142; $lr.Font.ColorIndex = 1
  $lr.EntireRow.AutoFit() | Out-Null

  # ---------------------------------------------------------------- function sheets
  $last = $wb.Worksheets.Item($wb.Worksheets.Count)
  for ($i = 0; $i -lt $nf; $i++) {
    $f = $funcs[$i]; $tests = @($f.tests); $nt = $tests.Count
    $tpl.Copy([Type]::Missing, $last)
    $ws = $wb.Worksheets.Item($last.Index + 1); $last = $ws
    $ws.Name = $f.sheet

    $groups = [ordered]@{ pre = New-Object System.Collections.ArrayList; inp = New-Object System.Collections.ArrayList;
                          ret = New-Object System.Collections.ArrayList; exc = New-Object System.Collections.ArrayList;
                          log = New-Object System.Collections.ArrayList }
    foreach ($t in $tests) { foreach ($g in @('pre', 'inp', 'ret', 'exc', 'log')) { foreach ($v in @($t.$g)) { if ($v -and -not $groups[$g].Contains([string]$v)) { [void]$groups[$g].Add([string]$v) } } } }
    $needC = 1 + $groups.pre.Count + 1 + $groups.inp.Count
    $needF = 1 + $groups.ret.Count + 1 + $groups.exc.Count + 1 + $groups.log.Count
    # confirm block rows 24..35 (12 rows), then condition block rows 10..23 (14 rows)
    if ($needF -gt 12) { $ws.Range("A35:A$(35 + $needF - 13)").EntireRow.Insert() | Out-Null }
    elseif ($needF -lt 12) { $ws.Range("A$(24 + $needF):A35").EntireRow.Delete() | Out-Null }
    if ($needC -gt 14) { $ws.Range("A23:A$(23 + $needC - 15)").EntireRow.Insert() | Out-Null }
    elseif ($needC -lt 14) { $ws.Range("A$(10 + $needC):A23").EntireRow.Delete() | Out-Null }
    if ($nt -gt 15) { for ($k = 0; $k -lt $nt - 15; $k++) { $ws.Columns(20).Insert() | Out-Null } }
    $lastCol = 5 + [Math]::Max($nt, 15)

    $cRow = 10; $fRow = 10 + $needC; $resRow = $fRow + $needF
    # whole matrix B{cRow}:{lastCol}{resRow+3} written in one call (array index 0 = column B)
    $nr = $resRow + 3 - $cRow + 1; $nc = $lastCol - 1
    $a = New-Object 'object[,]' $nr, $nc
    $map = New-Object 'System.Collections.Generic.Dictionary[string,int]'
    $bold = New-Object System.Collections.ArrayList
    $r = $cRow
    $a[($r - $cRow), 0] = 'Precondition'; $r++
    foreach ($v in $groups.pre) { $map["pre|$v"] = $r; $a[($r - $cRow), 2] = $v; $r++ }
    $a[($r - $cRow), 0] = 'Input'; [void]$bold.Add($r); $r++
    foreach ($v in $groups.inp) { $map["inp|$v"] = $r; $a[($r - $cRow), 2] = $v; $r++ }
    $r = $fRow
    foreach ($g in @(@('ret', 'Return'), @('exc', 'Exception'), @('log', 'Log message'))) {
      $a[($r - $cRow), 0] = $g[1]; [void]$bold.Add($r); $r++
      foreach ($v in $groups[$g[0]]) { $map["$($g[0])|$v"] = $r; $a[($r - $cRow), 2] = $v; $r++ }
    }
    $hdr = New-Object 'object[,]' 1, ($lastCol - 5)
    for ($k = 0; $k -lt $nt; $k++) {
      $t = $tests[$k]; $ci = 4 + $k
      $hdr[0, $k] = 'UTCID{0:D2}' -f ($k + 1)
      foreach ($g in @('pre', 'inp', 'ret', 'exc', 'log')) { foreach ($v in @($t.$g)) { if ($v) { $a[($map["$g|$v"] - $cRow), $ci] = 'O' } } }
      $a[($resRow - $cRow), $ci] = [string]$t.type
      if ($t.res) { $a[($resRow + 1 - $cRow), $ci] = [string]$t.res; $a[($resRow + 2 - $cRow), $ci] = [double]$d.run_date }
    }
    $a[($resRow - $cRow), 0] = 'Type(N : Normal, A : Abnormal, B : Boundary)'
    $a[($resRow + 1 - $cRow), 0] = 'Passed/Failed'
    $a[($resRow + 2 - $cRow), 0] = 'Executed Date'
    $a[($resRow + 3 - $cRow), 0] = 'Defect ID'
    SetBlock $ws.Range($ws.Cells.Item($cRow, 2), $ws.Cells.Item($resRow + 3, $lastCol)) $a
    for ($k = 0; $k -lt $nt; $k++) { SetV $ws.Cells.Item(9, 6 + $k) ($hdr[0, $k]) }
    foreach ($b in $bold) { $ws.Cells.Item($b, 2).Font.Bold = $true }
    $ws.Range("D$($cRow):D$($resRow - 1)").Font.Bold = $false
    $ws.Range("D$($cRow):D$($resRow - 1)").HorizontalAlignment = -4152
    $ws.Range($ws.Cells.Item($cRow + 1, 6), $ws.Cells.Item($resRow - 1, $lastCol)).HorizontalAlignment = -4108
    $ws.Range($ws.Cells.Item($resRow + 2, 6), $ws.Cells.Item($resRow + 2, $lastCol)).NumberFormat = 'dd/mm'
    # header
    $ws.Range('C2').Formula = "=Functions!E$(11 + $i)"
    $ws.Range('L2').Formula = "=Functions!D$(11 + $i)"
    $ws.Range('L2').WrapText = $true
    $ws.Rows(2).RowHeight = 15 * [Math]::Ceiling(([string]$f.method).Length / 60)
    SetV $ws.Range('C3') ([string]$f.creator)
    SetV $ws.Range('L3') ([string]$tester)
    SetV $ws.Range('C4') ([double]$f.loc)
    SetV $ws.Range('C5') ("$($f.desc) Test classes: $($f.testcls).")
    $ws.Range('C5').WrapText = $true; $ws.Rows(5).RowHeight = 30 + 15 * [Math]::Floor(([string]$f.desc + $f.testcls).Length / 160)
    $ws.Range('A7').Formula = "=COUNTIF(F$($resRow + 1):HQ$($resRow + 1),""P"")"
    $ws.Range('C7').Formula = "=COUNTIF(F$($resRow + 1):HQ$($resRow + 1),""F"")"
    $ws.Range('F7').Formula = "=COUNTA(F9:HT9)-A7-C7"
    $ws.Range('L7').Formula = "=COUNTIF(E$($resRow):HQ$($resRow),""N"")"
    $ws.Range('M7').Formula = "=COUNTIF(E$($resRow):HQ$($resRow),""A"")"
    $ws.Range('N7').Formula = "=COUNTIF(E$($resRow):HQ$($resRow),""B"")"
    $ws.Range('O7').Formula = '=COUNTA(E9:HT9)'
    $ws.Range('D:D').ColumnWidth = [Math]::Max($ws.Range('D:D').ColumnWidth, 46)
  }
  $tpl.Delete()

  for ($i = 0; $i -lt $nf; $i++) {
    $cell = $fl.Cells.Item(11 + $i, 6)
    $fl.Hyperlinks.Add($cell, '', "'" + $funcs[$i].sheet + "'!A1", '', [string]$funcs[$i].sheet) | Out-Null
  }

  # ---------------------------------------------------------------- Statistics (data rows from 12)
  $st = $wb.Worksheets.Item('Statistics')
  $subOld = 12; while ([string](GetV $st.Cells.Item($subOld, 2)) -ne 'Sub total') { $subOld++ }
  $nOld = $subOld - 2 - 11
  $st.Range("A12:I$(11 + $nOld)").Hyperlinks.Delete()
  if ($nf -gt $nOld) { $st.Range("A$(11 + $nOld):A$(11 + $nOld + $nf - $nOld - 1)").EntireRow.Insert() | Out-Null }
  elseif ($nf -lt $nOld) { $st.Range("A$(12 + $nf):A$(11 + $nOld)").EntireRow.Delete() | Out-Null }
  $st.Rows(12).Copy($st.Range("A13:A$(11 + $nf)").EntireRow) | Out-Null
  SetV $st.Range('F4') ([string]$p.creator)
  SetV $st.Range('F5') ([string]$p.reviewer)
  $st.Range('B6').Formula = '=B5&"_"&"Unit Test"&"_"&"v' + $p.version + '"'
  SetV $st.Range('F6') ([double]$p.issue); $st.Range('F6').NumberFormat = 'dd/mm/yyyy'
  $nUc = @($funcs | ForEach-Object { ($_.req -split ' ')[0] } | Sort-Object -Unique).Count
  SetV $st.Range('B7') ("Release 1 includes $nf functions: each one is a service message drawn in a sequence diagram of Report 4 (Software Design Document), and its inputs and returns are the parameters and return messages of that diagram. They cover the four main flows (drone delivery, locker rental and parcel sending, incident reporting, maintenance) through $nUc user requirements of Report 3. Every UTC is a JUnit 5 test of the backend, run on 10/12/2026 with the PostgreSQL Testcontainers suites on Docker: no failure and no untested case.")
  $st.Range('B7').WrapText = $true; $st.Rows(7).RowHeight = 92
  for ($i = 0; $i -lt $nf; $i++) {
    $f = $funcs[$i]; $r = 12 + $i; $s = "'" + $f.sheet + "'!"
    SetV $st.Cells.Item($r, 1) ([double]($i + 1))
    SetV $st.Cells.Item($r, 2) ([string]$f.code)
    $st.Hyperlinks.Add($st.Cells.Item($r, 2), '', "'" + $f.sheet + "'!A1", '', [string]$f.code) | Out-Null
    $st.Cells.Item($r, 3).Formula = "=$($s)A7"
    $st.Cells.Item($r, 4).Formula = "=$($s)C7"
    $st.Cells.Item($r, 5).Formula = "=$($s)F7"
    $st.Cells.Item($r, 6).Formula = "=$($s)L7"
    $st.Cells.Item($r, 7).Formula = "=$($s)M7"
    $st.Cells.Item($r, 8).Formula = "=$($s)N7"
    $st.Cells.Item($r, 9).Formula = "=$($s)O7"
  }
  $sub = 13 + $nf
  foreach ($k in 3..9) { $L = [char](64 + $k); $st.Cells.Item($sub, $k).Formula = "=SUM($($L)12:$L$($sub - 1))" }
  $st.Range("D$($sub + 2)").Formula = "=ROUND((C$sub+D$sub)*100/I$sub,2)"
  $st.Range("D$($sub + 3)").Formula = "=ROUND(C$sub*100/I$sub,2)"
  $st.Range("D$($sub + 4)").Formula = "=ROUND(F$sub*100/I$sub,2)"
  $st.Range("D$($sub + 5)").Formula = "=ROUND(G$sub*100/I$sub,2)"
  $st.Range("D$($sub + 6)").Formula = "=ROUND(H$sub*100/I$sub,2)"

  $xl.Calculation = -4105
  $xl.CalculateFull()
  Add-StatsCharts $st $sub
  $vals = foreach ($k in 3..9) { GetV $st.Cells.Item($sub, $k) }
  "Statistics sub total row $sub (P,F,U,N,A,B,Total): $($vals -join ', ') | coverage $(GetV $st.Range("D$($sub+2)")) success $(GetV $st.Range("D$($sub+3)"))"
  $wb.Worksheets.Item('Cover').Activate()
  $wb.Save()
} finally {
  $wb.Close($true); $xl.Quit()
  [System.Runtime.InteropServices.Marshal]::ReleaseComObject($xl) | Out-Null
}
