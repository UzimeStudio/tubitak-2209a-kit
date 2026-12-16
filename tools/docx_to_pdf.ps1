<#
.SYNOPSIS
  DOCX dosyasını Microsoft Word ile PDF'e dönüştürür; önce tüm field'ları günceller.
.EXAMPLE
  pwsh tools/docx_to_pdf.ps1 report/final/test.docx
  pwsh tools/docx_to_pdf.ps1 report/final/test.docx -Pdf report/final/test.pdf
.NOTES
  Kaynak DOCX değiştirilmez (kaydetmeden kapatılır). Word kurulu değilse hata verir;
  Word yoksa `tools/docx_to_pdf.py` LibreOffice'e düşer.
#>
param(
    [Parameter(Mandatory = $true)][string]$Docx,
    [string]$Pdf
)
$ErrorActionPreference = 'Stop'
$docxPath = (Resolve-Path $Docx).Path
if (-not $Pdf) { $Pdf = [IO.Path]::ChangeExtension($docxPath, '.pdf') }
$pdfPath = [IO.Path]::GetFullPath($Pdf)

$word = $null
$doc = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $doc = $word.Documents.Open($docxPath, $false, $true)   # ConfirmConversions=false, ReadOnly=true
    [void]$doc.Fields.Update()
    foreach ($toc in $doc.TablesOfContents) { [void]$toc.Update() }
    # Alan/TOC güncellemesi sayfa akışını değiştirir; Repaginate zorlanır.
    $doc.Repaginate()
    # 17=PDF, OpenAfter=no, OptimizeFor=print(0), Range=all(0), From/To, Item=content(0),
    # IncludeDocProps, KeepIRM, CreateBookmarks=headings(1), DocStructureTags, BitmapMissingFonts,
    # UseISO19005_1 (PDF/A-1: tüm yazı tipleri gömülür)
    $doc.ExportAsFixedFormat($pdfPath, 17, $false, 0, 0, 1, 1, 0, $true, $true, 1, $true, $true, $true)
}
finally {
    if ($null -ne $doc) {
        try { $doc.Close([ref]0) } catch { }                # 0 = wdDoNotSaveChanges
        [void][Runtime.InteropServices.Marshal]::ReleaseComObject($doc)
    }
    if ($null -ne $word) {
        try { $word.Quit() } catch { }
        [void][Runtime.InteropServices.Marshal]::ReleaseComObject($word)
    }
}
Write-Output "PDF: $pdfPath"
