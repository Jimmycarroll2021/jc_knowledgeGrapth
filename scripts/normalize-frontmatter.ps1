$ErrorActionPreference = 'Stop'

$repoRoot = Split-Path -Parent $PSScriptRoot
$today = '2026-04-21'

function Get-RelativePathCompat {
    param(
        [string]$BasePath,
        [string]$TargetPath
    )
    $baseUri = [uri](([System.IO.Path]::GetFullPath($BasePath)).TrimEnd('\') + '\')
    $targetUri = [uri]([System.IO.Path]::GetFullPath($TargetPath))
    return [uri]::UnescapeDataString($baseUri.MakeRelativeUri($targetUri).ToString()).Replace('/', '\')
}

$sourceMap = @{
    '00 - MOC.md'                                      = @('SRC-001', 'SRC-011', 'SRC-012')
    '01 - Operations.md'                               = @('SRC-001', 'SRC-013')
    'concepts\Knowledge Graph.md'                      = @('SRC-011', 'SRC-012', 'SRC-013')
    'concepts\Graph Neural Network.md'                 = @('SRC-001', 'SRC-008')
    'concepts\Triple (S-P-O).md'                       = @('SRC-002', 'SRC-011')
    'concepts\Node Embedding.md'                       = @('SRC-003', 'SRC-006', 'SRC-007')
    'concepts\Message Passing.md'                      = @('SRC-001', 'SRC-003')
    'concepts\Link Prediction.md'                      = @('SRC-002', 'SRC-007', 'SRC-008')
    'concepts\Inductive Learning.md'                   = @('SRC-004')
    'concepts\Transductive Learning.md'                = @('SRC-003')
    'concepts\Relational Inductive Bias.md'            = @('SRC-001')
    'concepts\Combinatorial Generalization.md'         = @('SRC-001')
    'concepts\Attention Mechanism.md'                  = @('SRC-005', 'SRC-010')
    'concepts\Random Walk.md'                          = @('SRC-006')
    'concepts\Heterogeneous Information Network.md'    = @('SRC-007', 'SRC-012')
    'concepts\Emergent Knowledge.md'                   = @('SRC-009', 'SRC-011')
    'algorithms\TransE.md'                             = @('SRC-002')
    'algorithms\GCN.md'                                = @('SRC-003')
    'algorithms\GraphSAGE.md'                          = @('SRC-004')
    'algorithms\GAT.md'                                = @('SRC-005')
    'algorithms\Node2Vec.md'                           = @('SRC-006')
    'algorithms\R-GCN.md'                              = @('SRC-007')
    'people\Thomas Kipf.md'                            = @('SRC-003', 'SRC-007')
    'people\William Hamilton.md'                       = @('SRC-004')
    'people\Peter Battaglia.md'                        = @('SRC-001')
    'people\Petar Velickovic.md'                       = @('SRC-005')
    'people\Jure Leskovec.md'                          = @('SRC-004', 'SRC-006')
    'paper-notes\Battaglia 2018 - Graph Networks.md'  = @('SRC-001')
    'paper-notes\Bordes 2013 - TransE.md'              = @('SRC-002')
    'paper-notes\Kipf 2016 - GCN.md'                   = @('SRC-003')
    'paper-notes\Hamilton 2017 - GraphSAGE.md'         = @('SRC-004')
    'paper-notes\Velickovic 2018 - GAT.md'             = @('SRC-005')
    'paper-notes\Grover 2016 - Node2Vec.md'            = @('SRC-006')
    'paper-notes\Schlichtkrull 2018 - R-GCN.md'        = @('SRC-007')
    'paper-notes\Wu 2019 - GNN Survey.md'              = @('SRC-008')
    'paper-notes\Jumper 2021 - AlphaFold2.md'          = @('SRC-010')
    'books\Building Knowledge Graphs - Barrasa & Webber.md' = @('SRC-011')
    'knowledgeforge\KF - Architecture Overview.md'     = @('SRC-001', 'SRC-009', 'SRC-011')
    'knowledgeforge\KF - Triple Primitive.md'          = @('SRC-002')
    'knowledgeforge\KF - Adapter Layer.md'             = @('SRC-009', 'SRC-011')
    'knowledgeforge\KF - Embedding Pipeline.md'        = @('SRC-003', 'SRC-004', 'SRC-006')
    'knowledgeforge\KF - Inference Engine.md'          = @('SRC-005', 'SRC-007', 'SRC-010')
    'knowledgeforge\KF - Query API.md'                 = @('SRC-011', 'SRC-012', 'SRC-013')
}

function Get-TypeFromPath {
    param([string]$RelativePath)
    if ($RelativePath -eq '00 - MOC.md') { return 'moc' }
    if ($RelativePath -eq '01 - Operations.md') { return 'system' }
    if ($RelativePath.StartsWith('concepts\')) { return 'concept' }
    if ($RelativePath.StartsWith('algorithms\')) { return 'algorithm' }
    if ($RelativePath.StartsWith('people\')) { return 'person' }
    if ($RelativePath.StartsWith('paper-notes\')) { return 'paper-note' }
    if ($RelativePath.StartsWith('books\')) { return 'book' }
    if ($RelativePath.StartsWith('knowledgeforge\')) { return 'knowledgeforge' }
    throw "Unsupported note path: $RelativePath"
}

function Get-TagFromType {
    param([string]$Type)
    switch ($Type) {
        'paper-note' { return 'paper' }
        default { return $Type }
    }
}

function Normalize-Note {
    param([string]$FullPath)

    $relativePath = Get-RelativePathCompat -BasePath $repoRoot -TargetPath $FullPath
    $relativeKey = $relativePath.Replace('/', '\')
    $type = Get-TypeFromPath -RelativePath $relativeKey
    $tag = Get-TagFromType -Type $type
    $sourceIds = if ($sourceMap.ContainsKey($relativeKey)) { $sourceMap[$relativeKey] } else { @() }

    $text = Get-Content -LiteralPath $FullPath -Raw
    $text = [regex]::Replace($text, "^(---\r?\n.*?\r?\n---\r?\n+)", '', [System.Text.RegularExpressions.RegexOptions]::Singleline)
    $text = $text -replace "(?m)^tags:\s*#\S+\s*\r?\n", ''
    $text = $text.TrimStart("`r", "`n")

    $aliasesBlock = "aliases: []"
    $sourceBlock = if ($sourceIds.Count -eq 0) { "source_ids: []" } else {
        "source_ids:`n" + (($sourceIds | ForEach-Object { "  - $_" }) -join "`n")
    }

    $frontmatter = @(
        '---'
        "type: $type"
        'status: active'
        $sourceBlock
        "last_compiled: $today"
        "last_reviewed: $today"
        $aliasesBlock
        'tags:'
        "  - $tag"
        '---'
        ''
    ) -join "`n"

    Set-Content -LiteralPath $FullPath -Value ($frontmatter + $text) -NoNewline
}

$targets = @()
$targets += Get-Item -LiteralPath (Join-Path $repoRoot '00 - MOC.md')
$targets += Get-Item -LiteralPath (Join-Path $repoRoot '01 - Operations.md')
$targets += Get-ChildItem -LiteralPath (Join-Path $repoRoot 'concepts') -Filter *.md -File
$targets += Get-ChildItem -LiteralPath (Join-Path $repoRoot 'algorithms') -Filter *.md -File
$targets += Get-ChildItem -LiteralPath (Join-Path $repoRoot 'people') -Filter *.md -File
$targets += Get-ChildItem -LiteralPath (Join-Path $repoRoot 'paper-notes') -Filter *.md -File
$targets += Get-ChildItem -LiteralPath (Join-Path $repoRoot 'books') -Filter *.md -File
$targets += Get-ChildItem -LiteralPath (Join-Path $repoRoot 'knowledgeforge') -Filter *.md -File

foreach ($target in $targets) {
    Normalize-Note -FullPath $target.FullName
    Write-Output "Normalized $(Get-RelativePathCompat -BasePath $repoRoot -TargetPath $target.FullName)"
}
