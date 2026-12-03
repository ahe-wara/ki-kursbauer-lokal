# Wandelt alle .docx im angegebenen Ordner mit Microsoft Word in PDF um.
param([string]$Folder)
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    Get-ChildItem -Path $Folder -Filter *.docx | Where-Object { $_.Name -notlike '~$*' } | ForEach-Object {
        $pdf = [System.IO.Path]::ChangeExtension($_.FullName, '.pdf')
        $doc = $word.Documents.Open($_.FullName, $false, $true)
        $doc.SaveAs([ref]$pdf, [ref]17)
        $doc.Close([ref]0)
        Write-Output "PDF: $pdf"
    }
} finally {
    $word.Quit()
}
