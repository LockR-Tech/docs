# Two pie charts under the Unit Test Statistics table: Passed / Failed / Untested and N / A / B.
function Add-StatsCharts($st, [int]$sub) {
  while ($st.ChartObjects().Count -gt 0) { $st.ChartObjects(1).Delete() }
  $top = $st.Cells.Item($sub + 8, 1).Top
  $left = $st.Cells.Item(1, 1).Left
  $w = ($st.Cells.Item(1, 10).Left - $left) / 2 - 10
  $specs = @(@('Passed Percent', '', 'C', 'E', @('Passed', 'Failed', 'Untested')), @('Test Type', '', 'F', 'H', @('N', 'A', 'B')))
  $x = $left
  foreach ($s in $specs) {
    $co = $st.ChartObjects().Add($x, $top, $w, 230)
    $ch = $co.Chart
    $ch.ChartType = 5   # xlPie
    $ser = $ch.SeriesCollection().NewSeries()
    $ser.Values = $st.Range("$($s[2])$($sub):$($s[3])$($sub)")
    $ser.XValues = $s[4]
    $ch.HasTitle = $true; $ch.ChartTitle.Text = $s[0]
    $ch.HasLegend = $true
    $ser.HasDataLabels = $true
    $ser.DataLabels().ShowPercentage = $true; $ser.DataLabels().ShowValue = $false; $ser.DataLabels().ShowCategoryName = $true
    $x += $w + 20
  }
}
