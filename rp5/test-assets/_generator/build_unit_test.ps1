param([string]$template, [string]$json, [string]$out)
# Fill Report5_Unit Test.xls (Cover, Functions, Statistics, one matrix sheet per function) keeping the template formats.
$ErrorActionPreference = 'Stop'
function SetV($rng, $val) { try { [void]$rng.GetType().InvokeMember('Value2', [Reflection.BindingFlags]::SetProperty, $null, $rng, @(,$val)) } catch { throw "SetV failed at $($rng.Worksheet.Name)!$($rng.Address(0,0)) : $($_.Exception.InnerException.Message)" } }
function GetV($rng) { return $rng.GetType().InvokeMember('Value2', [Reflection.BindingFlags]::GetProperty, $null, $rng, $null) }

$d = Get-Content -Raw -Encoding UTF8 $json | ConvertFrom-Json
$p = $d.project
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false; $xl.ScreenUpdating = $false
$wb = $xl.Workbooks.Open($template)
$wb.SaveAs($out, 56)
try {
  $xl.Calculation = -4135
  $funcs = @($d.funcs); $nf = $funcs.Count
  $tester = $p.creator

  # ---------------------------------------------------------------- Cover
  $c = $wb.Worksheets.Item('Cover')
  SetV $c.Range('B4') ([string]$p.name)
  SetV $c.Range('B5') ([string]$p.code)
  SetV $c.Range('F4') ([string]$p.creator)
  SetV $c.Range('F5') ([double]$p.issue); $c.Range('F5').NumberFormat = 'dd/mm/yyyy'
  $c.Range('B6').Formula = '=B5&"_"&"Unit Test"&"_"&"v' + $p.version + '"'
  $c.Range('F6').NumberFormat = '@'; SetV $c.Range('F6') ([string]$p.version)
  $r = 11
  foreach ($x in $p.roc_unit) {
    SetV $c.Cells.Item($r, 1) ([double]$x.date); $c.Cells.Item($r, 1).NumberFormat = 'dd/mm/yyyy'
    $c.Cells.Item($r, 2).NumberFormat = '@'; SetV $c.Cells.Item($r, 2) ([string]$x.ver)
    SetV $c.Cells.Item($r, 3) ([string]$x.item)
    SetV $c.Cells.Item($r, 4) ([string]$x.kind)
    SetV $c.Cells.Item($r, 5) ([string]$x.desc)
    SetV $c.Cells.Item($r, 6) ([string]$x.ref)
    $c.Rows($r).WrapText = $true
    $r++
  }

  # ---------------------------------------------------------------- Functions list
  $fl = $wb.Worksheets.Item('Functions')
  SetV $fl.Range('E4') ([string]$p.name)
  SetV $fl.Range('E5') ([string]$p.code)
  SetV $fl.Range('E6') ('N/A')
  SetV $fl.Range('E7') ("1. Server / build: JDK 21, Maven 3.9, Spring Boot 3 test slice`n2. Framework: JUnit 5, Mockito, AssertJ, Spring MockMvc`n3. Database: H2 / mocked repositories; PostgreSQL tests use Testcontainers (Docker)`n4. Command: mvn -B test on the backend repository (main branch)")
  $fl.Rows(7).RowHeight = 62
  if ($fl.UsedRange.Rows.Count -gt 11) {
    $fl.Range("A12:H$($fl.UsedRange.Rows.Count + 5)").ClearContents() | Out-Null
    $fl.Range("A12:H$($fl.UsedRange.Rows.Count + 5)").ClearFormats() | Out-Null
  }
  $fl.Rows(11).Copy($fl.Range("A11:A$(10 + $nf)").EntireRow) | Out-Null
  for ($i = 0; $i -lt $nf; $i++) {
    $f = $funcs[$i]; $r = 11 + $i
    SetV $fl.Cells.Item($r, 1) ([double]($i + 1))
    SetV $fl.Cells.Item($r, 2) ([string]$f.req)
    SetV $fl.Cells.Item($r, 3) ([string]$f.cls)
    SetV $fl.Cells.Item($r, 4) ([string]$f.method)
    SetV $fl.Cells.Item($r, 5) ([string]$f.code)
    SetV $fl.Cells.Item($r, 6) ([string]$f.sheet)
    SetV $fl.Cells.Item($r, 7) ([string]$f.desc)
    SetV $fl.Cells.Item($r, 8) ([string]$f.pre)
  }
  $lr = $fl.Range("A11:H$(10 + $nf)"); $lr.WrapText = $true; $lr.VerticalAlignment = -4160
  $lr.Font.Underline = -4142; $lr.Font.ColorIndex = 1
  $lr.EntireRow.AutoFit() | Out-Null

  # ---------------------------------------------------------------- function sheets
  $hasFunction1 = $false
  foreach ($ws in $wb.Worksheets) { if ($ws.Name -eq 'Function 1') { $hasFunction1 = $true; break } }
  if ($hasFunction1) {
    $tpl = $wb.Worksheets.Item('Function 1')
    $tplCrows = 21; $tplFstart = 31; $tplFend = 38; $tplFrows = 8
  } else {
    # Rebuilding from existing Report5_Unit Test_LockR.xls: clone 'F003 AuthService' (15 UTC columns F..T)
    $src = $wb.Worksheets.Item('F003 AuthService')
    $src.Copy([Type]::Missing, $wb.Worksheets.Item($wb.Worksheets.Count))
    $tpl = $wb.Worksheets.Item($wb.Worksheets.Count)
    $tpl.Name = '__UT_TPL__'
    for ($idx = $wb.Worksheets.Count - 1; $idx -ge 1; $idx--) {
      $ws = $wb.Worksheets.Item($idx)
      if ($ws.Name -notin @('Guideline', 'Cover', 'Functions', 'Statistics', '__UT_TPL__')) { $ws.Delete() }
    }
    $tplFstart = ($tpl.Columns(1).Find('Confirm')).Row
    $tplResStart = ($tpl.Columns(1).Find('Result')).Row
    $tplCrows = $tplFstart - 10
    $tplFend = $tplResStart - 1
    $tplFrows = $tplFend - $tplFstart + 1
  }

  $tpl.PageSetup.LeftHeader = $p.code + '_Unit Test'
  $last = $wb.Worksheets.Item($wb.Worksheets.Count)
  for ($i = 0; $i -lt $nf; $i++) {
    $f = $funcs[$i]; $tests = @($f.tests); $nt = $tests.Count
    $tpl.Copy([Type]::Missing, $last)
    $ws = $wb.Worksheets.Item($last.Index + 1); $last = $ws
    $ws.Name = $f.sheet

    # distinct values per group, in first-use order
    $groups = [ordered]@{ pre = New-Object System.Collections.ArrayList; inp = New-Object System.Collections.ArrayList;
                          ret = New-Object System.Collections.ArrayList; exc = New-Object System.Collections.ArrayList;
                          log = New-Object System.Collections.ArrayList }
    foreach ($t in $tests) { foreach ($g in @('pre', 'inp', 'ret', 'exc', 'log')) { foreach ($v in @($t.$g)) { if ($v -and -not $groups[$g].Contains([string]$v)) { [void]$groups[$g].Add([string]$v) } } } }
    $needC = 1 + $groups.pre.Count + 1 + $groups.inp.Count          # Precondition label, values, Input label, values
    $needF = 1 + $groups.ret.Count + 1 + $groups.exc.Count + 1 + $groups.log.Count

    $ws.Range('F9:T9').ClearContents() | Out-Null
    $ws.Range('L3:T3').Merge(); $ws.Range('L3').WrapText = $false
    $ws.Range('C2').NumberFormat = 'General'; $ws.Range('L2').NumberFormat = 'General'
    $ws.Range("B10:T$($tplFend + 4)").ClearContents() | Out-Null
    $ws.Range("B11:T$($tplFend)").UnMerge()
    # confirm block: rows $tplFstart..$tplFend
    if ($needF -gt $tplFrows) { $ws.Range("A$($tplFend):A$($tplFend + $needF - $tplFrows - 1)").EntireRow.Insert() | Out-Null }
    elseif ($needF -lt $tplFrows) { $ws.Range("A$($tplFstart + $needF):A$($tplFend)").EntireRow.Delete() | Out-Null }
    # condition block: rows 10..($tplFstart - 1)
    $condEnd = $tplFstart - 1
    if ($needC -gt $tplCrows) { $ws.Range("A$($condEnd):A$($condEnd + $needC - $tplCrows - 1)").EntireRow.Insert() | Out-Null }
    elseif ($needC -lt $tplCrows) { $ws.Range("A$(10 + $needC):A$($condEnd)").EntireRow.Delete() | Out-Null }
    # columns: template has 15 test columns F..T
    if ($nt -gt 15) { for ($k = 0; $k -lt $nt - 15; $k++) { $ws.Columns(20).Insert() | Out-Null } }
    $lastCol = 5 + [Math]::Max($nt, 15)

    $cRow = 10; $fRow = 10 + $needC; $resRow = $fRow + $needF
    $map = New-Object 'System.Collections.Generic.Dictionary[string,int]'
    $r = $cRow
    SetV $ws.Cells.Item($r, 2) ('Precondition'); $r++
    foreach ($v in $groups.pre) { $map["pre|$v"] = $r; SetV $ws.Cells.Item($r, 4) ($v); $r++ }
    SetV $ws.Cells.Item($r, 2) ('Input'); $ws.Cells.Item($r, 2).Font.Bold = $true; $r++
    foreach ($v in $groups.inp) { $map["inp|$v"] = $r; SetV $ws.Cells.Item($r, 4) ($v); $r++ }
    $r = $fRow
    foreach ($g in @(@('ret', 'Return'), @('exc', 'Exception'), @('log', 'Log message'))) {
      SetV $ws.Cells.Item($r, 2) ($g[1]); $ws.Cells.Item($r, 2).Font.Bold = $true; $r++
      foreach ($v in $groups[$g[0]]) { $map["$($g[0])|$v"] = $r; SetV $ws.Cells.Item($r, 4) ($v); $r++ }
    }
    $ws.Range("D$($cRow):D$($resRow - 1)").Font.Bold = $false
    $ws.Range("D$($cRow):D$($resRow - 1)").HorizontalAlignment = -4152
    for ($k = 0; $k -lt $nt; $k++) {
      $t = $tests[$k]; $col = 6 + $k
      SetV $ws.Cells.Item(9, $col) ('UTCID{0:D2}' -f ($k + 1))
      foreach ($g in @('pre', 'inp', 'ret', 'exc', 'log')) { foreach ($v in @($t.$g)) { if ($v) { SetV $ws.Cells.Item($map["$g|$v"], $col) ('O') } } }
      SetV $ws.Cells.Item($resRow, $col) ([string]$t.type)
      if ($t.res) { SetV $ws.Cells.Item($resRow + 1, $col) ([string]$t.res); SetV $ws.Cells.Item($resRow + 2, $col) ([double]$d.run_date) }
    }
    $ws.Range($ws.Cells.Item($cRow + 1, 6), $ws.Cells.Item($resRow - 1, $lastCol)).HorizontalAlignment = -4108
    $ws.Range($ws.Cells.Item($resRow + 2, 6), $ws.Cells.Item($resRow + 2, $lastCol)).NumberFormat = 'dd/mm'
    # result labels (rows moved with the blocks)
    SetV $ws.Cells.Item($resRow, 2) ('Type(N : Normal, A : Abnormal, B : Boundary)')
    SetV $ws.Cells.Item($resRow + 1, 2) ('Passed/Failed')
    SetV $ws.Cells.Item($resRow + 2, 2) ('Executed Date')
    SetV $ws.Cells.Item($resRow + 3, 2) ('Defect ID')
    # header
    $ws.Range('C2').Formula = "=Functions!E$(11 + $i)"
    $ws.Range('L2').Formula = "=Functions!D$(11 + $i)"
    SetV $ws.Range('C3') ([string]$f.creator)
    SetV $ws.Range('L3') ([string]$tester)
    SetV $ws.Range('C4') ([double]$f.loc)
    SetV $ws.Range('C5') ("$($f.desc) Test class: $($f.testcls).")
    $ws.Range('C5').WrapText = $true; $ws.Rows(5).RowHeight = 28
    $ws.Range('A7').Formula = "=COUNTIF(F$($resRow + 1):HQ$($resRow + 1),""P"")"
    $ws.Range('C7').Formula = "=COUNTIF(F$($resRow + 1):HQ$($resRow + 1),""F"")"
    $ws.Range('F7').Formula = "=COUNTA(E9:HT9)-A7-C7"
    $ws.Range('L7').Formula = "=COUNTIF(E$($resRow):HQ$($resRow),""N"")"
    $ws.Range('M7').Formula = "=COUNTIF(E$($resRow):HQ$($resRow),""A"")"
    $ws.Range('N7').Formula = "=COUNTIF(E$($resRow):HQ$($resRow),""B"")"
    $ws.Range('O7').Formula = '=COUNTA(E9:HT9)'
  }
  foreach ($n in '__UT_TPL__', 'Function 1', 'Function 2', 'Function3', 'Example') {
    try { $wb.Worksheets.Item($n).Delete() } catch {}
  }

  # hyperlinks from the Functions list
  for ($i = 0; $i -lt $nf; $i++) {
    $cell = $fl.Cells.Item(11 + $i, 6)
    $fl.Hyperlinks.Add($cell, '', "'" + $funcs[$i].sheet + "'!A1", '', [string]$funcs[$i].sheet) | Out-Null
  }

  # ---------------------------------------------------------------- Statistics
  $st = $wb.Worksheets.Item('Statistics')
  SetV $st.Range('C4') ([string]$p.name)
  SetV $st.Range('B5') ([string]$p.code)
  $st.Range('B4:C4').WrapText = $true
  $st.Rows(4).RowHeight = 28
  SetV $st.Range('F4') ([string]$p.creator)
  SetV $st.Range('F5') ([string]$p.reviewer)
  $st.Range('B6').Formula = '=B5&"_"&"Unit Test"&"_"&"v' + $p.version + '"'
  SetV $st.Range('F6') ([double]$p.issue); $st.Range('F6').NumberFormat = 'dd/mm/yyyy'
  $ciTotalFmt = "{0:N0}" -f [int]$d.ci_summary.total
  $ciPassedFmt = "{0:N0}" -f [int]$d.ci_summary.passed
  SetV $st.Range('B7') ("Release 1 includes $nf functions across 10 backend services (auth, user, store, order, payment, loyalty, notification, locker, iot, assistant; $ciTotalFmt JUnit tests across $($d.ci_summary.mods) modules: $ciPassedFmt passed, $($d.ci_summary.failed) failed, $($d.ci_summary.skipped) skipped without Docker on 14/12/2026). Untested = PostgreSQL Testcontainers tests skipped when Docker is unavailable.")
  $st.Range('B7:I7').WrapText = $true
  $st.Rows(7).RowHeight = 58

  $curSub = ($st.Columns(2).Find('Sub total')).Row
  $sub = 13 + $nf
  $diff = $sub - $curSub
  if ($diff -gt 0) {
    $st.Range("A$($curSub - 1):A$($curSub - 2 + $diff)").EntireRow.Insert() | Out-Null
  } elseif ($diff -lt 0) {
    $st.Range("A$($sub - 1):A$($curSub - 2)").EntireRow.Delete() | Out-Null
  }
  $st.Rows(12).Copy($st.Range("A12:A$(11 + $nf)").EntireRow) | Out-Null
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
  foreach ($k in 3..9) { $L = [char](64 + $k); $st.Cells.Item($sub, $k).Formula = "=SUM($($L)12:$L$($sub - 1))" }
  $st.Range("D$($sub + 2)").Formula = "=ROUND((C$sub+D$sub)*100/I$sub,2)"
  $st.Range("D$($sub + 3)").Formula = "=ROUND(C$sub*100/I$sub,2)"
  $st.Range("D$($sub + 4)").Formula = "=ROUND(F$sub*100/I$sub,2)"
  $st.Range("D$($sub + 5)").Formula = "=ROUND(G$sub*100/I$sub,2)"
  $st.Range("D$($sub + 6)").Formula = "=ROUND(H$sub*100/I$sub,2)"
  $st.Range("D$($sub + 2):D$($sub + 6)").NumberFormat = 'General'

  $xl.Calculation = -4105
  $xl.CalculateFull()
  $vals = foreach ($k in 3..9) { GetV $st.Cells.Item($sub, $k) }
  "Statistics sub total (P,F,U,N,A,B,Total): $($vals -join ', ') | coverage $(GetV $st.Range("D$($sub+2)")) success $(GetV $st.Range("D$($sub+3)"))"
  $wb.Worksheets.Item('Cover').Activate()
  $wb.Save()
} finally {
  $wb.Close($true); $xl.Quit()
  [System.Runtime.InteropServices.Marshal]::ReleaseComObject($xl) | Out-Null
}
