$file = "templates\clubhome\apply.html"
$content = Get-Content $file -Raw -Encoding UTF8
$content = $content -replace 'blood=="', 'blood == "'
Set-Content $file -Value $content -Encoding UTF8 -NoNewline
Write-Host "File updated - replaced blood== with blood == "
