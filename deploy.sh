#!/bin/bash

terraform init
terraform apply -auto-approve


# public_ip=$(terraform output -raw coughoverflow_public_ip)

# # Write the public URL to api.txt
# echo "http://$public_ip:5000/" > api.txt