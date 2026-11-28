param([Parameter(Mandatory=$true)][string]$InputFile,[Parameter(Mandatory=$true)][string]$OutputFile)
$ErrorActionPreference = 'Stop'
$wordInstance = $null
$documentInstance = $null
try {
  $wordInstance = New-Object -ComObject Word.Application
  $wordInstance.Visible = $false
  $wordInstance.DisplayAlerts = 0
  $wordInstance.AutomationSecurity = 3
  $documentInstance = $wordInstance.Documents.Open($InputFile, $false, $false, $false)
  $documentInstance.Repaginate()
  $documentInstance.ExportAsFixedFormat($OutputFile,17)
  Write-Output ("Páginas Word: " + $documentInstance.ComputeStatistics(2))
} finally {
  if ($null -ne $documentInstance) { $documentInstance.Close(0); [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($documentInstance) }
  if ($null -ne $wordInstance) { $wordInstance.Quit(); [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($wordInstance) }
}
