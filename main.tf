terraform {
    required_providers {
        aws = {
            source  = "hashicorp/aws"
            version = "~> 4.0"
        }
    }
}

provider "aws" {
    region = "us-east-1"
    shared_credentials_files = ["./credentials"]
    default_tags {
        tags = {
            Course       = "CSSE6400"
            Name         = "CoughOverflow"
            Automation   = "Terraform"
        }
    }
}

resource "aws_instance" "cough-server" { 
#    ami = "ami-08b5b3a93ed654d19" 
   ami = "ami-00a929b66ed6e0de6"
   
   instance_type = "t2.micro" 
   key_name = "vockey" 
 
   tags = { 
      Name = "cough" 
   } 
   user_data = file("./serve-cough.sh")
   security_groups = [aws_security_group.cough-server.name]
}

resource "aws_security_group" "cough-server" { 
    name = "cough-server" 
    description = "Cough Overflow HTTP access" 
    
    ingress { 
        from_port = 80 
        to_port = 80 
        protocol = "tcp" 
        cidr_blocks = ["0.0.0.0/0"] 
    } 
    ingress {
        from_port = 22
        to_port = 22
        protocol = "tcp"
        cidr_blocks = ["0.0.0.0/0"]
    }
    
    egress { 
        from_port = 0 
        to_port = 0 
        protocol = "-1" 
        cidr_blocks = ["0.0.0.0/0"] 
    } 
}

output "cough-url" { 
    value = aws_instance.cough-server.public_ip 
}

resource "local_file" "url" {
    content  = "http://my-url/"  # Replace this string with a URL from your Terraform.
    filename = "./api.txt"
}
