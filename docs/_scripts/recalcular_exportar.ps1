# Abre a planilha no Excel, recalcula tudo, salva e exporta os graficos como PNG.
$path = "C:\hub-comercial\docs\Planilha_Estatistica_Elyplast.xlsx"
$imgDir = "C:\hub-comercial\docs\img\planilha"
New-Item -ItemType Directory -Force $imgDir | Out-Null
$x = New-Object -ComObject Excel.Application
$x.Visible = $false
$x.DisplayAlerts = $false
try {
    $wb = $x.Workbooks.Open($path)
    $x.CalculateFull()
    $wb.Save()
    $names = @{
        "Vendas_Mensais" = @("grafico_linha_venda_x_meta");
        "Categorias"     = @("grafico_colunas_venda_categoria", "grafico_pizza_situacao_clientes");
        "Frequencias"    = @("grafico_histograma_valor_pedidos");
        "Regressao"      = @("grafico_dispersao_regressao")
    }
    foreach ($ws in $wb.Worksheets) {
        $n = $ws.ChartObjects().Count
        for ($i = 1; $i -le $n; $i++) {
            $co = $ws.ChartObjects($i)
            $base = if ($names.ContainsKey($ws.Name) -and $names[$ws.Name].Count -ge $i) { $names[$ws.Name][$i - 1] } else { "$($ws.Name)_$i" }
            $file = Join-Path $imgDir "$base.png"
            $ws.Activate()
            $co.Activate() | Out-Null
            $ok = $co.Chart.Export($file, "PNG")
            Write-Output "$($ws.Name) #$i -> $file ($ok)"
        }
    }
    $wb.Worksheets.Item(1).Activate()
    $wb.Save()
    $wb.Close($false)
}
finally {
    $x.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($x) | Out-Null
}
