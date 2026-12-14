param([string]$template, [string]$json, [string]$out)
# Fill Report5_Test Report.xlsx (Cover, Test Cases, Test Statistics, one sheet per module) keeping the template formats.
$ErrorActionPreference = 'Stop'
function SetV($rng, $val) { try { [void]$rng.GetType().InvokeMember('Value2', [Reflection.BindingFlags]::SetProperty, $null, $rng, @(,$val)) } catch { throw "SetV failed at $($rng.Worksheet.Name)!$($rng.Address(0,0)) : $($_.Exception.InnerException.Message) :: $(($val | Out-String).Substring(0, [Math]::Min(200, ($val | Out-String).Length)))" } }
$d = Get-Content -Raw -Encoding UTF8 $json | ConvertFrom-Json
$p = $d.project
$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false; $xl.DisplayAlerts = $false; $xl.ScreenUpdating = $false
$wb = $xl.Workbooks.Open($template)
$wb.SaveAs($out, 51)
try {
  $xl.Calculation = -4135   # manual while filling

  # ---------------------------------------------------------------- Cover
  $c = $wb.Worksheets.Item('Cover')
  SetV $c.Range('B4') ($p.name)
  SetV $c.Range('B5') ($p.code)
  SetV $c.Range('F4') ($p.creator)
  SetV $c.Range('F5') ([double]$p.issue); $c.Range('F5').NumberFormat = 'dd/mm/yyyy'
  $c.Range('B6').Formula = '=B5&"_"&"Test Report"&"_"&"v' + $p.version + '"'
  $c.Range('F6').NumberFormat = '@'; SetV $c.Range('F6') ([string]$p.version)
  $r = 11
  foreach ($x in $p.roc_report) {
    SetV $c.Cells.Item($r, 1) ([double]$x.date); $c.Cells.Item($r, 1).NumberFormat = 'dd/mm/yyyy'
    $c.Cells.Item($r, 2).NumberFormat = '@'; SetV $c.Cells.Item($r, 2) ([string]$x.ver)
    SetV $c.Cells.Item($r, 3) ([string]$x.item)
    SetV $c.Cells.Item($r, 4) ([string]$x.kind)
    SetV $c.Cells.Item($r, 5) ([string]$x.desc)
    SetV $c.Cells.Item($r, 6) ([string]$x.ref)
    $c.Rows($r).WrapText = $true
    $r++
  }

  # ---------------------------------------------------------------- module sheets
  $hasFeature1 = $false
  foreach ($ws in $wb.Worksheets) { if ($ws.Name -eq 'Feature 1') { $hasFeature1 = $true; break } }
  if ($hasFeature1) {
    $tpl = $wb.Worksheets.Item('Feature 1')
  } else {
    # Rebuilding from an existing Report5_Test Report_LockR.xlsx: clone 'Sign Up' as __TPL__ and remove old module sheets
    $src = $wb.Worksheets.Item(4)
    $src.Copy([Type]::Missing, $wb.Worksheets.Item($wb.Worksheets.Count))
    $tpl = $wb.Worksheets.Item($wb.Worksheets.Count)
    $tpl.Name = '__TPL__'
    for ($idx = $wb.Worksheets.Count - 1; $idx -ge 4; $idx--) {
      $ws = $wb.Worksheets.Item($idx)
      if ($ws.Name -ne '__TPL__') { $ws.Delete() }
    }
  }

  $tpl.PageSetup.LeftHeader = $p.code + '_Test Report'
  $last = $wb.Worksheets.Item($wb.Worksheets.Count)
  foreach ($m in $d.modules) {
    $tpl.Copy([Type]::Missing, $last)
    $ws = $wb.Worksheets.Item($last.Index + 1)
    $ws.Name = $m.sheet
    $last = $ws
    $n = $m.cases.Count
    SetV $ws.Range('B2') ($m.name)
    SetV $ws.Range('B3') ($m.req)
    SetV $ws.Range('A11') ($m.name)
    # Clear any excess old rows and format rows 12..(11+n) cleanly from row 12
    if ($ws.UsedRange.Rows.Count -gt 12) {
      $ws.Range("A13:O$($ws.UsedRange.Rows.Count + 5)").Clear() | Out-Null
    }
    $ws.Rows(12).Copy($ws.Range("A12:A$(11 + $n)").EntireRow) | Out-Null
    $ws.Range("A12:O$(11 + $n)").ClearContents() | Out-Null
    for ($i = 0; $i -lt $n; $i++) {
      $t = $m.cases[$i]; $r = 12 + $i
      SetV $ws.Cells.Item($r, 1) ([string]$t.id)
      SetV $ws.Cells.Item($r, 2) ([string]$t.desc)
      SetV $ws.Cells.Item($r, 3) ([string]$t.proc)
      SetV $ws.Cells.Item($r, 4) ([string]$t.exp)
      SetV $ws.Cells.Item($r, 5) ([string]$t.pre)

      # Round 1 (cols F, G, H)
      SetV $ws.Cells.Item($r, 6) ([string]$t.r1.res)
      if ($t.r1.date) { SetV $ws.Cells.Item($r, 7) ([double]$t.r1.date) }
      if ($t.r1.tester) { SetV $ws.Cells.Item($r, 8) ([string]$t.r1.tester) }

      # Round 2 (cols I, J, K)
      SetV $ws.Cells.Item($r, 9) ([string]$t.r2.res)
      if ($t.r2.date) { SetV $ws.Cells.Item($r, 10) ([double]$t.r2.date) }
      if ($t.r2.tester) { SetV $ws.Cells.Item($r, 11) ([string]$t.r2.tester) }

      # Round 3 (cols L, M, N)
      SetV $ws.Cells.Item($r, 12) ([string]$t.r3.res)
      if ($t.r3.date) { SetV $ws.Cells.Item($r, 13) ([double]$t.r3.date) }
      if ($t.r3.tester) { SetV $ws.Cells.Item($r, 14) ([string]$t.r3.tester) }

      # Note (col O)
      if ($t.note) { SetV $ws.Cells.Item($r, 15) ([string]$t.note) }
    }
    # Round 1 = F, Round 2 = I, Round 3 = L
    foreach ($pair in @(@(6, 'F'), @(7, 'I'), @(8, 'L'))) {
      $row = $pair[0]; $col = $pair[1]
      foreach ($k in 2..5) { $ws.Cells.Item($row, $k).Formula = "=COUNTIF(`$$($col)12:`$$($col)998,$([char](64 + $k))5)" }
    }
    $rng = $ws.Range("A12:O$(11 + $n)")
    $rng.WrapText = $true
    $rng.VerticalAlignment = -4160
    $rng.Font.Italic = $false
    $rng.Font.ColorIndex = 1
    foreach ($dcol in 'G', 'J', 'M') { $ws.Range("$($dcol)12:$($dcol)$(11 + $n)").NumberFormat = 'dd/mm/yyyy' }
    foreach ($col in 'H', 'K', 'N') { $ws.Columns($col).ColumnWidth = 17 }
    $rng.EntireRow.AutoFit() | Out-Null
    for ($r = 12; $r -le 11 + $n; $r++) { $ws.Rows($r).RowHeight = [Math]::Min(409, $ws.Rows($r).RowHeight + 8) }
    $ws.Rows(3).RowHeight = 34
  }
  foreach ($drop in '__TPL__', 'Feature 1', 'Feature 2') {
    try { $wb.Worksheets.Item($drop).Delete() } catch {}
  }

  # ---------------------------------------------------------------- Test Cases list
  $tc = $wb.Worksheets.Item('Test Cases')
  $tc.Range('D3').Formula = '=Cover!B4'
  $tc.Range('D4').Formula = '=Cover!B5'
  SetV $tc.Range('D5') ("1. Server: Azure virtual machine running the Spring Boot microservices with Docker Compose (api.locker-drone.tech)`n2. Database: PostgreSQL 16 (one database per service), pgvector for the assistant`n3. Web browser: Google Chrome (latest) for the admin web admin.locker-drone.tech`n4. Mobile: Android 11+ phone with the Lock.R app; mobile web on Chrome`n5. Locker: cabinet CAB-TU01 with Raspberry Pi controller and kiosk touch screen`n6. Messaging: RabbitMQ, MQTT broker; SePay (VietQR) in test mode")
  $nm = $d.modules.Count
  $tc.Range('B10:F200').Clear() | Out-Null
  $tc.Rows(9).Copy($tc.Range("A9:A$(8 + $nm)").EntireRow) | Out-Null
  for ($i = 0; $i -lt $nm; $i++) {
    $m = $d.modules[$i]; $r = 9 + $i
    SetV $tc.Cells.Item($r, 2) ([double]($i + 1))
    SetV $tc.Cells.Item($r, 3) ($m.name)
    SetV $tc.Cells.Item($r, 4) ($m.sheet)
    $tc.Hyperlinks.Add($tc.Cells.Item($r, 4), '', "'" + $m.sheet + "'!A1", '', $m.sheet) | Out-Null
    SetV $tc.Cells.Item($r, 5) ($m.req)
    SetV $tc.Cells.Item($r, 6) ($m.pre)
  }
  $lst = $tc.Range("B9:F$(8 + $nm)"); $lst.WrapText = $true; $lst.VerticalAlignment = -4160
  foreach ($col in 'C', 'E', 'F') { $f = $tc.Range("$($col)9:$col$(8 + $nm)").Font; $f.Underline = -4142; $f.ColorIndex = 1 }
  $lst.EntireRow.AutoFit() | Out-Null
  for ($r = 9; $r -le 8 + $nm; $r++) { $tc.Rows($r).RowHeight = [Math]::Min(409, $tc.Rows($r).RowHeight + 8) }
  $tc.Rows(5).RowHeight = 100

  # ---------------------------------------------------------------- Test Statistics
  $st = $wb.Worksheets.Item('Test Statistics')
  SetV $st.Range('C3') ($p.name)
  SetV $st.Range('C4') ($p.code)
  SetV $st.Range('G3') ($p.creator)
  SetV $st.Range('G4') ($p.reviewer)
  $st.Range('C5').Formula = '=C4&"_"&"Test Report"&"_"&"v' + $p.version + '"'
  SetV $st.Range('H5') ([double]$p.issue); $st.Range('H5').NumberFormat = 'dd/mm/yyyy'
  SetV $st.Range('C6') ("Release 1 includes $nm modules across 3 execution rounds (Round 1: 28/09-08/11, Round 2: 11/11-07/12, Round 3: 08/12-13/12/2026). Per-module rows show Round 3 (final) results.")

  # Locate existing Sub total row and adjust rows between 11 and Sub total cleanly
  $subFound = $st.Columns(3).Find('Sub total')
  $curSub = $subFound.Row
  $needSub = 12 + $nm
  $diff = $needSub - $curSub
  if ($diff -gt 0) {
    $st.Range("A$($curSub - 1):A$($curSub - 2 + $diff)").EntireRow.Insert() | Out-Null
  } elseif ($diff -lt 0) {
    $st.Range("A$($needSub - 1):A$($curSub - 2)").EntireRow.Delete() | Out-Null
  }
  $st.Rows(11).Copy($st.Range("A11:A$(10 + $nm)").EntireRow) | Out-Null
  for ($i = 0; $i -lt $nm; $i++) {
    $m = $d.modules[$i]; $r = 11 + $i; $s = "'" + $m.sheet + "'!"
    SetV $st.Cells.Item($r, 2) ([double]($i + 1))
    $st.Cells.Item($r, 3).Formula = "=$($s)B2"
    # Per-module table shows Final Round 3 (row 8 of each sheet)
    $st.Cells.Item($r, 4).Formula = "=$($s)B8"
    $st.Cells.Item($r, 5).Formula = "=$($s)C8"
    $st.Cells.Item($r, 6).Formula = "=$($s)D8"
    $st.Cells.Item($r, 7).Formula = "=$($s)E8"
    $st.Cells.Item($r, 8).Formula = "=$($s)B4"
  }
  $sub = 12 + $nm
  foreach ($col in 'D', 'E', 'F', 'G', 'H') { $st.Range("$col$sub").Formula = "=SUM($($col)11:$col$($sub - 1))" }
  $st.Range("E$($sub + 2)").Formula = "=ROUND((D$sub+E$sub)*100/(H$sub-G$sub),2)"
  $st.Range("E$($sub + 3)").Formula = "=ROUND(D$sub*100/(H$sub-G$sub),2)"
  $st.Range("E$($sub + 2):E$($sub + 3)").NumberFormat = 'General'

  # Add Round 1 / Round 2 / Round 3 Comparison Summary below Test successful coverage
  $firstSheet = $d.modules[0].sheet
  $lastSheet = $d.modules[$nm - 1].sheet
  $rsHdr = $sub + 5
  $st.Range("B$($rsHdr):H$($rsHdr + 10)").Clear() | Out-Null
  $st.Rows(10).Copy($st.Rows($rsHdr)) | Out-Null
  SetV $st.Cells.Item($rsHdr, 2) ('Round')
  SetV $st.Cells.Item($rsHdr, 3) ('Execution Period')
  SetV $st.Cells.Item($rsHdr, 4) ('Passed')
  SetV $st.Cells.Item($rsHdr, 5) ('Failed')
  SetV $st.Cells.Item($rsHdr, 6) ('Pending')
  SetV $st.Cells.Item($rsHdr, 7) ('N/A')
  SetV $st.Cells.Item($rsHdr, 8) ('Pass Rate (%)')

  $roundDefs = @(
    @(1, 'Round 1', '28/09/2026 - 08/11/2026', 6),
    @(2, 'Round 2', '11/11/2026 - 07/12/2026', 7),
    @(3, 'Round 3', '08/12/2026 - 13/12/2026', 8)
  )
  foreach ($rd in $roundDefs) {
    $rr = $rsHdr + $rd[0]
    $mRow = $rd[3]
    $st.Rows(11).Copy($st.Rows($rr)) | Out-Null
    SetV $st.Cells.Item($rr, 2) ($rd[1])
    SetV $st.Cells.Item($rr, 3) ($rd[2])
    $st.Cells.Item($rr, 4).Formula = "=SUM('$firstSheet`:$lastSheet'!B$mRow)"
    $st.Cells.Item($rr, 5).Formula = "=SUM('$firstSheet`:$lastSheet'!C$mRow)"
    $st.Cells.Item($rr, 6).Formula = "=SUM('$firstSheet`:$lastSheet'!D$mRow)"
    $st.Cells.Item($rr, 7).Formula = "=SUM('$firstSheet`:$lastSheet'!E$mRow)"
    $st.Cells.Item($rr, 8).Formula = "=ROUND(D$rr*100/(SUM('$firstSheet`:$lastSheet'!B4)-G$rr),2)"
    $st.Cells.Item($rr, 8).NumberFormat = 'General'
  }
  $st.Range("H$($rsHdr + 1):H$($rsHdr + 3)").NumberFormat = 'General'
  $st.Range("C6:H6").WrapText = $true
  $st.Rows(6).RowHeight = 32
  $st.Columns('C').ColumnWidth = 46

  $xl.Calculation = -4105
  $xl.CalculateFull()
  $wb.Worksheets.Item('Cover').Activate()
  $wb.Save()
  "Test Statistics (Round 3): passed=$($st.Range("D$sub").Value2) failed=$($st.Range("E$sub").Value2) pending=$($st.Range("F$sub").Value2) total=$($st.Range("H$sub").Value2) coverage=$($st.Range("E$($sub+2)").Value2) success=$($st.Range("E$($sub+3)").Value2)"
  foreach ($idx in 1..3) {
    $rr = $rsHdr + $idx
    "Round $($idx): P=$($st.Cells.Item($rr,4).Value2) F=$($st.Cells.Item($rr,5).Value2) W=$($st.Cells.Item($rr,6).Value2) NA=$($st.Cells.Item($rr,7).Value2) PassRate=$($st.Cells.Item($rr,8).Value2)%"
  }
} finally {
  $wb.Close($true); $xl.Quit()
  [System.Runtime.InteropServices.Marshal]::ReleaseComObject($xl) | Out-Null
}
