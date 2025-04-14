#!/bin/bash 
yum install -y httpd 
systemctl enable httpd 
systemctl start httpd 
 
yum install -y git 
cd /var/www/html 
git clone -b stage-2 https://github.com/CSSE6400/coughoverflow-akshgarg10.git .

chmod +x local.sh

./local.sh