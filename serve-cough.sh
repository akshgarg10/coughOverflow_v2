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

# Run the Docker container (replace this with your actual image)
# Assuming you have built and tagged your Docker image (replace <your_image_name>)
# docker run -d -p 5000:5000 <your_image_name>

# Optionally, you can check if the container is running
# docker ps