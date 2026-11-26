# Preenche o modelo de relatório da Fatec com o conteúdo de conteudo.json, usando o Word.
# Uso: powershell -File preencher_relatorio.ps1 <modelo.docx> <conteudo.json> <saida.docx>
param([string]$Modelo, [string]$Json, [string]$Saida)
$ErrorActionPreference = 'Stop'
$spec = Get-Content $Json -Raw -Encoding UTF8 | ConvertFrom-Json
Copy-Item $Modelo $Saida -Force
$w = New-Object -ComObject Word.Application
$w.Visible = $false; $w.DisplayAlerts = 0
$d = $w.Documents.Open($Saida)
function Cor($hex) { $r = [Convert]::ToInt32($hex.Substring(0,2),16); $g = [Convert]::ToInt32($hex.Substring(2,2),16); $b = [Convert]::ToInt32($hex.Substring(4,2),16); return $b*65536 + $g*256 + $r }
try {
  # ---------- estilos ----------
  function NovoEstilo($nome) { try { return $d.Styles.Item($nome) } catch { return $d.Styles.Add($nome, 1) } }
  $corpo = NovoEstilo 'Corpo Hub'; $corpo.BaseStyle = $d.Styles.Item(-1)
  $corpo.Font.Name = 'Arial'; $corpo.Font.Size = 11; $corpo.Font.Bold = 0; $corpo.Font.Color = 0
  $corpo.ParagraphFormat.Alignment = 3; $corpo.ParagraphFormat.SpaceBefore = 0; $corpo.ParagraphFormat.SpaceAfter = 6
  $corpo.ParagraphFormat.LineSpacingRule = 5; $corpo.ParagraphFormat.LineSpacing = 13.8
  $corpo.ParagraphFormat.FirstLineIndent = 0; $corpo.ParagraphFormat.LeftIndent = 0
  $codigo = NovoEstilo 'Codigo Hub'; $codigo.BaseStyle = $corpo
  $codigo.Font.Name = 'Consolas'; $codigo.Font.Size = 8.5; $codigo.ParagraphFormat.Alignment = 0
  $codigo.ParagraphFormat.SpaceAfter = 8; $codigo.ParagraphFormat.LineSpacingRule = 0
  $codigo.ParagraphFormat.LeftIndent = 8; $codigo.ParagraphFormat.RightIndent = 8
  $codigo.ParagraphFormat.Shading.BackgroundPatternColor = (Cor 'F2F3EF')
  $fonteSt = NovoEstilo 'Fonte Hub'; $fonteSt.BaseStyle = $corpo
  $fonteSt.Font.Size = 9; $fonteSt.Font.Color = (Cor '555555'); $fonteSt.ParagraphFormat.Alignment = 1; $fonteSt.ParagraphFormat.SpaceAfter = 12
  $leg = $d.Styles.Item(-35); $leg.Font.Name = 'Arial'; $leg.Font.Size = 9; $leg.Font.Bold = 1; $leg.Font.Italic = 0; $leg.Font.Color = 0
  $leg.ParagraphFormat.Alignment = 1; $leg.ParagraphFormat.SpaceBefore = 4; $leg.ParagraphFormat.SpaceAfter = 4
  $mar = $d.Styles.Item(-49); $mar.Font.Name = 'Arial'; $mar.Font.Size = 11; $mar.ParagraphFormat.SpaceAfter = 3; $mar.ParagraphFormat.Alignment = 3
  $larguraMax = $d.PageSetup.PageWidth - $d.PageSetup.LeftMargin - $d.PageSetup.RightMargin

  # ---------- capa e equipe ----------
  function Troca($de, $para) {
    $f = $d.Content.Find; $f.ClearFormatting(); $f.Replacement.ClearFormatting()
    [void]$f.Execute($de, $true, $false, $false, $false, $false, $true, 1, $false, $para, 2)
  }
  Troca 'Aluno 01' $spec.aluno
  foreach ($n in '02','03','04','05') { Troca "Aluno $n" '' }
  Troca '<um nome pelo qual o grupo será conhecido>' $spec.grupo
  Troca '<coloque aqui o nome dos alunos>' $spec.aluno
  # quebras de linha que sobraram na capa
  foreach ($p in $d.Tables.Item(1).Range.Paragraphs) {
    if ($p.Range.Text -like "*$($spec.aluno)*") { $f = $p.Range.Find; [void]$f.Execute('^l', $false, $false, $false, $false, $false, $true, 0, $false, '', 2) }
  }
  # nome do grupo (o marcador do modelo não é achado pelo Find)
  foreach ($t in $d.Tables) {
    if ($t.Range.Text -like '*Nome do Grupo*') {
      $c = $t.Cell(1,1).Range; $i = $c.Text.IndexOf('<')
      if ($i -ge 0) { $r = $d.Range($c.Start + $i, $c.End - 1); $r.Text = $spec.grupo; $r.Font.Color = -16777216; $r.Font.Bold = 0 }
      break
    }
  }
  # nome do aluno sem o vermelho de marcador do modelo
  $f = $d.Content.Find; $f.ClearFormatting(); $f.Replacement.ClearFormatting(); $f.Replacement.Font.Color = -16777216
  [void]$f.Execute($spec.aluno, $true, $false, $false, $false, $false, $true, 1, $true, $spec.aluno, 2)
  foreach ($t in $d.Tables) {
    if ($t.Range.Text -like '*Nome Completo*') {
      $t.Cell(2,4).Range.Text = $spec.email
      try { $d.Range($t.Cell(4,1).Range.Start, $t.Cell(11,4).Range.End).Rows.Delete() } catch { "aviso: linhas 02-05 da equipe não removidas" }
      break
    }
  }

  # ---------- remove os textos de instrução do modelo ----------
  for ($i = $d.Paragraphs.Count; $i -ge 1; $i--) {
    $p = $d.Paragraphs.Item($i); $tx = $p.Range.Text.Trim()
    foreach ($a in $spec.deletar) { if ($tx.StartsWith($a)) { $p.Range.Delete() | Out-Null; break } }
  }

  # ---------- localiza os títulos ----------
  $tit = @()
  foreach ($p in $d.Paragraphs) { if ($p.OutlineLevel -lt 10) { $tit += [pscustomobject]@{ t = $p.Range.Text.Trim(); s = $p.Range.Start } } }
  $alvos = @()
  foreach ($sec in $spec.secoes) {
    $k = -1; for ($i = 0; $i -lt $tit.Count; $i++) { if ($tit[$i].t.StartsWith($sec.ancora)) { $k = $i; break } }
    if ($k -lt 0) { throw "Título não encontrado: $($sec.ancora)" }
    $pos = if ($k + 1 -lt $tit.Count) { $tit[$k+1].s } else { -1 }
    $alvos += [pscustomobject]@{ sec = $sec; pos = $pos }
  }
  if ($alvos | Where-Object { $_.pos -lt 0 }) { $d.Content.InsertParagraphAfter() }
  $fim = $d.Content.End - 1
  foreach ($a in $alvos) {
    if ($a.pos -lt 0) { $a.pos = $fim }
    # recua sobre parágrafos vazios e quebras de página antes do próximo título,
    # para o texto ficar antes delas (senão sobra página em branco)
    $p = $d.Range($a.pos, $a.pos).Paragraphs.Item(1).Previous()
    while ($p -ne $null -and $p.OutlineLevel -eq 10 -and ($p.Range.Text -replace "[\s\f\x0B\x0C]", '') -eq '' -and $p.Range.Tables.Count -eq 0) {
      $a.pos = $p.Range.Start; $p = $p.Previous()
    }
  }
  foreach ($s in -2,-3,-4) { $d.Styles.Item($s).ParagraphFormat.KeepWithNext = -1 }

  # ---------- inserção (de trás para frente, para as posições não mudarem) ----------
  $script:pos = 0
  function InsP($texto, $estilo) {
    $r = $d.Range($script:pos, $script:pos)
    $r.InsertAfter($texto + "`r")
    $r.Style = $estilo
    $r.ListFormat.RemoveNumbers()
    $r.Font.Reset(); $r.ParagraphFormat.Reset()
    $script:pos = $r.End
    return $r
  }
  function Espaco() { $r = InsP '' $corpo; $r.ParagraphFormat.SpaceAfter = 0; $r.Font.Size = 4 }
  foreach ($a in ($alvos | Sort-Object pos -Descending)) {
    $script:pos = $a.pos
    foreach ($bl in $a.sec.blocos) {
      switch ($bl.t) {
        'p' {
          $r = InsP $bl.text $corpo
          if ($bl.bold) { $r.Font.Bold = 1; $r.ParagraphFormat.KeepWithNext = -1; $r.ParagraphFormat.SpaceBefore = 6 }
          if ($bl.highlight) { $r.HighlightColorIndex = 7 }
        }
        'h3' {
          $r = $d.Range($script:pos, $script:pos); $r.InsertAfter($bl.text + "`r")
          $r.Style = $d.Styles.Item(-4); $r.Font.Reset(); $script:pos = $r.End
        }
        'src' { [void](InsP $bl.text $fonteSt) }
        'cap' { $r = InsP $bl.text $leg; $r.ParagraphFormat.KeepWithNext = -1 }
        'link' { $r = InsP $bl.text $corpo; $r2 = $d.Range($r.Start, $r.End - 1); [void]$d.Hyperlinks.Add($r2, $bl.text) }
        'bullets' { foreach ($it in $bl.items) { [void](InsP $it $mar) } }
        'code' { [void](InsP ($bl.text -replace "`n", [string][char]11) $codigo) }
        'img' {
          $r = InsP '' $corpo
          $r.ParagraphFormat.Alignment = 1; $r.ParagraphFormat.KeepWithNext = -1; $r.ParagraphFormat.SpaceAfter = 2
          $alvo = $d.Range($r.Start, $r.Start)
          $sh = $d.InlineShapes.AddPicture($bl.path, $false, $true, $alvo)
          $sh.LockAspectRatio = -1
          $larg = [single][Math]::Min([double]$bl.width_cm * 28.3465, [double]$larguraMax)
          $sh.Width = $larg
          $script:pos = $sh.Range.Paragraphs.Item(1).Range.End
          $r = InsP $bl.caption $leg
        }
        'table' {
          $linhas = @(); foreach ($ln in $bl.rows) { $linhas += (($ln | ForEach-Object { ($_ -replace "`t", ' ') }) -join "`t") }
          $r = InsP ($linhas -join "`r") $corpo
          $nc = $bl.rows[0].Count
          $t = $r.ConvertToTable(1, $bl.rows.Count, $nc)
          $t.Style = $d.Styles.Item(-155)
          $t.Range.Font.Name = 'Arial'; $t.Range.Font.Size = [single][double]$bl.font
          $t.Range.ParagraphFormat.Alignment = 0; $t.Range.ParagraphFormat.SpaceAfter = 0; $t.Range.ParagraphFormat.SpaceBefore = 0
          $t.Range.ParagraphFormat.LineSpacingRule = 0
          $t.TopPadding = 2; $t.BottomPadding = 2
          $t.Rows.Item(1).Range.Font.Bold = 1; $t.Rows.Item(1).HeadingFormat = -1
          $t.Rows.Item(1).Shading.BackgroundPatternColor = (Cor 'DDE9E0')
          $t.Borders.OutsideColor = (Cor '9DB5A5'); $t.Borders.InsideColor = (Cor 'C9D3CC')
          for ($j = 1; $j -le $nc; $j++) { $t.Columns.Item($j).Width = [single]([double]$bl.widths[$j-1] * 28.3465) }
          $t.Rows.AllowBreakAcrossPages = 0
          $script:pos = $t.Range.End
          Espaco
        }
      }
    }
  }

  # ---------- sumário e campos ----------
  foreach ($toc in $d.TablesOfContents) { $toc.Update() }
  [void]$d.Fields.Update()
  $d.Save()
  $pdf = [IO.Path]::ChangeExtension($Saida, '.pdf')
  $d.ExportAsFixedFormat($pdf, 17)
  "ok paginas=" + $d.ComputeStatistics(2)
} finally { $d.Close(0) | Out-Null; $w.Quit() }
