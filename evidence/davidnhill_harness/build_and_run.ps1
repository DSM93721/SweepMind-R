$ErrorActionPreference = "Stop"
$work = "C:\Users\benin\Documents\deepseek-harness\default-workspace\davidnhill_head2head"
$jdk  = "$work\jdk"
$out  = "$work\out"
$repo = "$work\Minesweeper"
$harness = "$work\harness_src"

# 1. extract JDK (if not already)
if (-not (Test-Path "$jdk\bin\javac.exe")) {
    Write-Output "Extracting JDK..."
    $zip = "$work\temurin21.zip"
    if (-not (Test-Path $zip)) { throw "zip missing" }
    Expand-Archive -Path $zip -DestinationPath $work -Force
    # Adoptium zip extracts to jdk-21.x.y+... folder
    $extracted = Get-ChildItem $work -Directory | Where-Object { $_.Name -like "jdk-*" } | Select-Object -First 1
    if (-not $extracted) { throw "no jdk-* dir found after extract" }
    if ($extracted.FullName -ne $jdk) { Rename-Item $extracted.FullName $jdk }
}
$javac = "$jdk\bin\javac.exe"
$java  = "$jdk\bin\java.exe"
Write-Output "javac = $javac"
& $javac -version

# 2. compile
$srcs = @("$repo\Asynchronous\src", "$repo\MinesweeperGameState\src", "$repo\MineSweeperSolver\src", $harness)
$list = "$work\srcs.txt"
$files = @()
foreach ($s in $srcs) { $files += Get-ChildItem $s -Recurse -Filter "*.java" | ForEach-Object { $_.FullName } }
Write-Output ("java files: " + $files.Count)
Set-Content -Path $list -Value ($files -join "`n")
if (Test-Path $out) { Remove-Item $out -Recurse -Force }
New-Item -ItemType Directory -Force -Path $out | Out-Null
Write-Output "Compiling..."
& $javac -nowarn -Xlint:none -encoding UTF-8 -d $out "@$list" 2> "$work\compile.err"
$rc = $LASTEXITCODE
Get-Content "$work\compile.err" -ErrorAction SilentlyContinue | Select-Object -First 40
if ($rc -ne 0) { Write-Output "COMPILE FAILED rc=$rc (see compile.err)"; exit 1 }
Write-Output "Compile OK"

# 3. run on both corpora (per-board output)
$corpus = "C:\Users\benin\Documents\deepseek-harness\default-workspace\deliverables\Minesweep_AI_v17_release\bench\corpus"
foreach ($c in @("expert_rand_safe","expert_rand_zero")) {
    Write-Output "=== Running DavidNHill on $c ==="
    & $java -Xms256m -Xmx1g -XX:+UseParallelGC -cp $out Main "$corpus\$c.txt" 2>&1 | Out-File -FilePath "$work\dh_$c.txt" -Encoding utf8
    $agg = Get-Content "$work\dh_$c.txt" | Select-String "AGGREGATE" | Select-Object -Last 1
    Write-Output "$c : $agg"
}
Write-Output "=== ALL DONE ==="
