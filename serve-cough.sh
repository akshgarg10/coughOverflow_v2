#!/bin/bash 
yum install -y httpd 
systemctl enable httpd 
systemctl start httpd 
 
yum install -y git 

# yum install -y docker
# systemctl enable docker
# systemctl start docker


cd /var/www/html 
git clone -b stage-2 https://github.com/CSSE6400/coughoverflow-akshgarg10.git .

# Make sure local.sh is executable
chmod +x local.sh

# Run the script
./local.sh
