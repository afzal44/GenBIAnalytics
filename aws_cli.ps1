# Download installer
$url = "https://awscli.amazonaws.com/AWSCLIV2.msi"
$output = "$env:USERPROFILE\Downloads\AWSCLIV2.msi"
Invoke-WebRequest -Uri $url -OutFile $output

# Run installer
Start-Process msiexec.exe -ArgumentList "/i $output /quiet" -Wait