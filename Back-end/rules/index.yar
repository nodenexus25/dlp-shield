rule Suspicious_Base64_Command
{
    strings:
        $base64 = "base64"
        $cmd = "powershell"
        $enc = "-enc"
    condition:
        all of them
}

rule Trojan_Dropper_JS
{
    strings:
        $a1 = "ActiveXObject"
        $a2 = "WScript.Shell"
        $a3 = "Shell.Application"
    condition:
        2 of them
}
