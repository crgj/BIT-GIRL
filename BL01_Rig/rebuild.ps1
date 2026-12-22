param(
 [string] $Blender = 'C:/Program Files/Blender Foundation/Blender 5.1/blender.exe',
 [switch] $Stills, [switch] $Motion, [switch] $Album, [switch] $CheckOnly
)
$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8='1'
Push-Location -LiteralPath $PSScriptRoot
function Invoke-BL01Step([string] $Name,[string] $Exe,[string[]] $Options) {
    Write-Host "BL-01  /  $Name"
    & $Exe @Options *> "./checks/$Name.log"
    $Code=$LASTEXITCODE
    if ($Code -ne 0) {
        Get-Content -LiteralPath "./checks/$Name.log" -Tail 16
        throw "$Name exited with $Code"
    }
}
function Invoke-BL01Blender([string] $Name,[string] $Scene='--factory-startup',[string[]] $Extra=@()) {
    $Options=@('-b',$Scene,'-t','10','--python-exit-code','1','-P',"$Name.py",'--') + $Extra
    Invoke-BL01Step $Name $Blender $Options
}
try {
    foreach ($Folder in 'cache','renders','checks') {
        New-Item -ItemType Directory -Force -Path $Folder | Out-Null
    }
    $Rig='BL01_白翎.blend'
    if (!$CheckOnly) {
        Invoke-BL01Blender probe
        Invoke-BL01Blender read_maps
        foreach ($Name in 'prepare','fit','routes','detail','chassis','socket_layout','finish_maps','audit','elbow') { Invoke-BL01Step $Name python @("$Name.py") }
        Invoke-BL01Blender build
        Invoke-BL01Blender export $Rig
    }
    Invoke-BL01Blender validate $Rig
    Invoke-BL01Blender assembly_check $Rig
    Invoke-BL01Blender roundtrip
    Invoke-BL01Blender digit_clearance $Rig
    Invoke-BL01Blender liner_check $Rig @('poses')
    if ($Stills) {
        Invoke-BL01Blender render $Rig ('40 Front,1,1320,2112,正面 Profile,1,1104,2112,侧面 Back,1,1320,2112,背面 Portrait,1,1200,1368,头部 Chest,1,1200,1000,02_肌束 Temple,1,1200,1000,01_面甲 Nape,1,1200,1000,03_颈背 Shoulder,1,1200,1000,04_肩肘 Hip,1,1200,1000,05_骨盆 Hand,1,1200,1000,06_手腕 Action,25,1040,1220,抬臂 Action,49,1040,1220,转身 Fingers,1,1200,1200,07_指链 Spine,1,1000,1800,08_脊柱 Rail,1,1350,900,09_承力管 Flex,73,1200,1200,10_屈指 Hinge,1,1200,1000,11_指轴 Root,1,1200,1000,12_接座 Camber,1,1200,1000,13_胸廓 Cap,1,1200,1000,14_肩壳'.Split(' '))
        Invoke-BL01Step colour python @('grade.py','renders')
        Invoke-BL01Step plate node @('turnaround.cjs')
    }
    if ($Motion) {
        Invoke-BL01Blender motion $Rig
        Invoke-BL01Step encode ffmpeg @('-y','-loglevel','error','-framerate','12','-i','cache/motion/%03d.png','-frames:v','48','-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart','renders/BL01_动作检查.mp4')
    }
    if ($Stills -and $Motion) {
        Invoke-BL01Step release python @('audit_release.py')
        Invoke-BL01Step gallery node @('check_gallery.cjs')
    }
    if ($Album) {
        Invoke-BL01Step plates node @('plates.cjs')
        Invoke-BL01Step album python @('album.py')
    }
} finally { Pop-Location }
