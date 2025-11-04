module "map_mw_required_tags" {
  source          = "spacelift.io/uopx/required-tags/aws"
  version         = "1.0.1"
  application_key = "dl-dk-lambda"
  module_key      = "dl_lambda"
  repository      = "https://bitbucket.org/codeuopx/dl-dk-lambda-prod-terraform/src/master/"
  additional_tags = {
    terraform  = "tfc"
    team_name  = "DataKnights"
    created_by = "dataknights@phoenix.edu"
  }
}

module "upload_to_s3" {
  source         = "../upload"
  admin_bucket   = var.s3_bucket
  deploy_key     = var.s3_key
  path_to_script = var.source_code_path
  tags           = module.map_mw_required_tags.tags
}

resource "aws_lambda_function" "lambda_function" {
  s3_bucket                      = var.s3_bucket
  s3_key                         = var.s3_key
  function_name                  = var.function_name
  role                           = var.role
  handler                        = var.handler
  source_code_hash               = filebase64sha256(var.source_code_path)
  runtime                        = var.runtime
  memory_size                    = var.memory_size
  timeout                        = var.timeout
  reserved_concurrent_executions = "1"
  layers                         = var.layers
  environment {
    variables = var.env_vars
  }
  tags = module.map_mw_required_tags.tags

  depends_on = [module.upload_to_s3]
}


