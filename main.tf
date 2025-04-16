terraform {
    required_providers {
        aws = {
            source  = "hashicorp/aws"
            version = "~> 4.0"
        }
        docker = {
            source = "kreuzwerker/docker" 
            version = "3.0.2" 
        }
    }
}

provider "aws" {
    region = "us-east-1"
    shared_credentials_files = ["./credentials"]
    default_tags {
        tags = {
            Course = "CSSE6400"
            Name = "CoughOverflow"
            Automation = "Terraform"
        }
    }
}

data "aws_ami" "latest" { 
    most_recent = true 
    owners = ["amazon"] 
    
    filter { 
        name = "name" 
        values = ["al2023-ami-2023*"] 
    } 
 
    filter {
        name = "root-device-type" 
        values = ["ebs"] 
    } 
 
    filter { 
        name = "virtualization-type" 
        values = ["hvm"] 
    } 
 
    filter { 
        name = "architecture" 
        values = ["x86_64"] 
    } 
}

resource "aws_instance" "cough-server" { 
#    ami = "ami-08b5b3a93ed654d19" 
   ami = data.aws_ami.latest.id
    # ami = "ami-0e731c8a588258d0d"
   
   instance_type = "t2.micro" 
   key_name = "vockey" 
 
   security_groups = [aws_security_group.cough-server.name]
   user_data = file("./serve-cough.sh")
   
   tags = { 
      Name = "cough" 
   } 
}

resource "aws_security_group" "cough-server" { 
    name = "cough-server" 
    description = "Cough Overflow HTTP access" 
    
    ingress { 
        from_port = 5000
        to_port = 5000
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

locals { 
    image = "${aws_ecr_repository.coughoverflow.repository_url}:latest"
    database_username = "administrator" 
    database_password = "foobarbaz12345" # This is bad! 
} 
 
resource "aws_db_instance" "coughoverflow_database" { 
    allocated_storage = 20 
    max_allocated_storage = 1000 
    engine = "postgres" 
    engine_version = "17" 
    instance_class = "db.t3.micro" 
    db_name = "todo" 
    username = local.database_username 
    password = local.database_password 
    parameter_group_name = "default.postgres17" 
    skip_final_snapshot = true 
    vpc_security_group_ids = [aws_security_group.coughoverflow_database.id] 
    publicly_accessible = true 
    
    tags = { 
        Name = "coughoverflow_database" 
    } 
}

resource "aws_security_group" "coughoverflow_database" { 
    name = "coughoverflow_database" 
    description = "Allow inbound Postgresql traffic" 
    
    ingress { 
        from_port = 5432 
        to_port = 5432 
        protocol = "tcp" 
        cidr_blocks = ["0.0.0.0/0"] 
    } 
    
    egress { 
        from_port = 0 
        to_port = 0 
        protocol = "-1" 
        cidr_blocks = ["0.0.0.0/0"] 
        ipv6_cidr_blocks = ["::/0"] 
    } 
    
    tags = { 
        Name = "coughoverflow_database" 
    } 
}



data "aws_ecr_authorization_token" "ecr_token" {} 
 
provider "docker" { 
    registry_auth { 
        address = data.aws_ecr_authorization_token.ecr_token.proxy_endpoint 
        username = data.aws_ecr_authorization_token.ecr_token.user_name 
        password = data.aws_ecr_authorization_token.ecr_token.password 
    } 
}
resource "aws_ecr_repository" "coughoverflow" { 
    name = "coughoverflow" 
}

resource "docker_image" "coughoverflow" { 
    name = "${aws_ecr_repository.coughoverflow.repository_url}:latest" 
    build { 
        context = "." 
    } 
} 
 
resource "docker_registry_image" "coughoverflow" { 
    name = docker_image.coughoverflow.name 
}