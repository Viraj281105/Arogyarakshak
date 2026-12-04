param([string]$InDocx, [string]$OutDocx, [string]$OutPdf)
$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($InDocx, $false, $false)
    # Mirrored margins (work book Annexure V); left = inside, right = outside.
    foreach ($s in $doc.Sections) { $s.PageSetup.MirrorMargins = -1 }
    # Black Times New Roman for every style Word may apply, including TOC hyperlinks.
    foreach ($n in @("Normal", "Hyperlink", "TOC 1", "TOC 2", "Table of Figures", "Header", "Footer", "Caption", "List Paragraph", "Heading 4", "Heading 5", "Heading 6")) {
        try {
            $st = $doc.Styles.Item($n)
            $st.Font.Name = "Times New Roman"
            $st.Font.Color = 0
        } catch { Write-Output "style not present: $n" }
    }
    try { $doc.Styles.Item("Hyperlink").Font.Underline = 0 } catch {}
    try {
        $tf = $doc.Styles.Item("Table of Figures").ParagraphFormat
        $tf.LineSpacingRule = 0; $tf.SpaceAfter = 1
        $doc.Styles.Item("Table of Figures").Font.Bold = 0
    } catch {}
    for ($pass = 0; $pass -lt 2; $pass++) {
        $doc.Fields.Update() | Out-Null
        foreach ($t in $doc.TablesOfContents) { $t.Update() | Out-Null }
        foreach ($t in $doc.TablesOfFigures) { $t.Update() | Out-Null }
        $doc.Repaginate()
    }
    # Spaces after list labels and inside field results otherwise fall back to Word's default fonts.
    # Word draws the tab after an automatic list label in Arial, so freeze labels as text first.
    $doc.ConvertNumbersToText()
    $doc.Content.Font.Name = "Times New Roman"
    foreach ($lt in $doc.ListTemplates) { foreach ($lv in $lt.ListLevels) { $lv.Font.Name = "Times New Roman" } }
    foreach ($t in $doc.TablesOfContents) { $t.Range.Font.Name = "Times New Roman" }
    foreach ($t in $doc.TablesOfFigures) { $t.Range.Font.Name = "Times New Roman"; $t.Range.Font.Bold = 0 }
    # Fields 2 and 3 are the figure and table lists; they take the bold TOC 1 style otherwise.
    foreach ($i in 2, 3) { $doc.TablesOfContents.Item($i).Range.Font.Bold = 0 }
    $doc.Repaginate()
    $pages = $doc.ComputeStatistics(2)
    Write-Output "PAGES=$pages TOCS=$($doc.TablesOfContents.Count)"
    $doc.SaveAs2($OutDocx, 16)
    $doc.ExportAsFixedFormat($OutPdf, 17, $false, 0, 0, 0, 0, 0, $true, $true, 1, $true, $true, $false)
    $doc.Close($false)
} finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
