
# module "br_inference_profile" {
#     source = "./modules/bedrock"
#     ai_inference_profile_name = "inf-prof-name"
#     description = "Desc"
#     claude_model_arn = "arn:aws:bedrock:us-east-1::foundation-model/anthropic.claude-3-5-sonnet-20240620-v1:0"
#     tags = {
#     Environment = "dev"
#     Owner       = "gaurav.hoksote@gmail.com"
#     Project     = "bedrock-inference"
#   }
# }

# module "call_context_kb_ingest_lambda_function" {
#   source               = "./modules/lambda"
#   s3_bucket            = var.admin_bucket
#   s3_key               = "lambda/call_context/call_context_kb_ingest.zip"
#   permissions_boundary = var.permissions_boundary
#   runtime              = "python3.11"
#   memory_size          = "512"
#   timeout              = "900"
#   function_name        = "call_context_kb_ingest"
#   handler              = "call_context_kb_ingest.lambda_handler"
#   source_code_path     = "./scripts/call_context/call_context_kb_ingest.zip"
#   role                 = "arn:aws:iam::324765430599:role/dl_dk_call_context_lambda"
#   env_vars = {
#     llm_model = module.br_inference_profile.inference_profile_arn
#   }
#   layers     = []
#   created_by = "gaurav.hoskote@gmail.com"
# }

# resource "aws_lambda_permission" "call_context_kb_ingest_trigger" {
#   statement_id  = "AllowExecutionFromS3Bucket"
#   action        = "lambda:InvokeFunction"
#   function_name = module.call_context_kb_ingest_lambda_function.function_name
#   principal     = "s3.amazonaws.com"
#   source_arn    = "arn:aws:s3:::uopx-dfs-prod-infra"
# }

