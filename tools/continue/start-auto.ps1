$nodePath = Join-Path $env:ProgramFiles 'nodejs/node.exe'
$cliPath = Join-Path $env:APPDATA 'npm/node_modules/@continuedev/cli/dist/cn.js'
$configPath = Join-Path $env:USERPROFILE '.continue/config.yaml'

& $nodePath $cliPath --config $configPath --auto @args
