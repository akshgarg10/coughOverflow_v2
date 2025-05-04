#!/bin/bash

terraform init
terraform apply -auto-approve


# Extract the DNS name from Terraform output
dns_name=$(terraform output -raw coughoverflow_dns_name)

# Format the URL properly and save it to api.txt
echo "http://$dns_name/" > api.txt