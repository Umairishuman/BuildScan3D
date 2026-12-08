# Render a .pptx to PDF with the installed PowerPoint (exact fonts), for visual QA.
# Does not close a PowerPoint the user already has open: Quit() only when this script started it.
param([string]$pptx, [string]$pdf)
$running = @(Get-Process POWERPNT -ErrorAction SilentlyContinue).Count -gt 0
$pp = New-Object -ComObject PowerPoint.Application
try {
    $p = $pp.Presentations.Open($pptx, -1, 0, 0)   # read-only, titled, no window
    $p.SaveAs($pdf, 32)                             # ppSaveAsPDF
    $p.Close()
    "rendered $pdf (PowerPoint was already running: $running)"
} finally {
    if (-not $running) { $pp.Quit() }
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($pp) | Out-Null
}
