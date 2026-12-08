param([string]$InDocx, [string]$OutDocx, [string]$OutPdf)
$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($InDocx, $false, $false)
    # Black Times New Roman for the styles Word adds itself, including contents hyperlinks.
    foreach ($n in @("Normal", "Hyperlink", "TOC 1", "TOC 2", "TOC 3", "TOC 4", "Table of Figures", "Header", "Footer", "Caption", "List Paragraph")) {
        try { $st = $doc.Styles.Item($n); $st.Font.Name = "Times New Roman"; $st.Font.Color = 0 } catch { Write-Output "style not present: $n" }
    }
    try { $doc.Styles.Item("Hyperlink").Font.Underline = 0 } catch {}
    foreach ($lt in $doc.ListTemplates) { foreach ($lv in $lt.ListLevels) { $lv.Font.Name = "Times New Roman" } }
    for ($pass = 0; $pass -lt 2; $pass++) {
        $doc.Fields.Update() | Out-Null
        foreach ($t in $doc.TablesOfContents) { $t.Update() | Out-Null }
        foreach ($t in $doc.TablesOfFigures) { $t.Update() | Out-Null }
        $doc.Repaginate()
    }
    $pages = $doc.ComputeStatistics(2)
    Write-Output "PAGES=$pages TOCS=$($doc.TablesOfContents.Count) TOFS=$($doc.TablesOfFigures.Count)"
    $doc.SaveAs2($OutDocx, 16)
    $doc.ExportAsFixedFormat($OutPdf, 17, $false, 0, 0, 0, 0, 0, $true, $true, 1, $true, $true, $false)
    $doc.Close($false)
} finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
