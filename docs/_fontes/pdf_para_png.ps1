# Converte páginas de um PDF em PNG usando o leitor de PDF do próprio Windows (Windows.Data.Pdf).
# Uso: powershell -File pdf_para_png.ps1 <arquivo.pdf> <pasta-saida> [largura]
param([string]$Pdf, [string]$Saida, [int]$Largura = 900)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Data.Pdf.PdfDocument, Windows.Data.Pdf, ContentType = WindowsRuntime]
$null = [Windows.Storage.Streams.InMemoryRandomAccessStream, Windows.Storage.Streams, ContentType = WindowsRuntime]
$asTask = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' } | Select-Object -First 1
$asTaskAction = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncAction' } | Select-Object -First 1
function Espera($op, [Type]$tipo) { $t = $asTask.MakeGenericMethod($tipo).Invoke($null, @($op)); $t.Wait(); $t.Result }
function EsperaAcao($op) { $t = $asTaskAction.Invoke($null, @($op)); $t.Wait() }
New-Item -ItemType Directory -Force $Saida | Out-Null
$arq = Espera ([Windows.Storage.StorageFile]::GetFileFromPathAsync($Pdf)) ([Windows.Storage.StorageFile])
$doc = Espera ([Windows.Data.Pdf.PdfDocument]::LoadFromFileAsync($arq)) ([Windows.Data.Pdf.PdfDocument])
for ($i = 0; $i -lt $doc.PageCount; $i++) {
  $pg = $doc.GetPage($i)
  $mem = New-Object Windows.Storage.Streams.InMemoryRandomAccessStream
  $op = New-Object Windows.Data.Pdf.PdfPageRenderOptions; $op.DestinationWidth = $Largura
  EsperaAcao ($pg.RenderToStreamAsync($mem, $op))
  $net = [System.IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($mem)
  $fs = [IO.File]::Create((Join-Path $Saida ('p{0:D2}.png' -f ($i + 1))))
  $net.CopyTo($fs); $fs.Close(); $pg.Dispose()
}
"paginas: " + $doc.PageCount
