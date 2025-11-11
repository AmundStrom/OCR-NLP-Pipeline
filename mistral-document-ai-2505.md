AZURE_API_KEY: ''

Get Started

1. Authentication using API Key
   For Serverless API Endpoints, deploy the Model to generate the endpoint URL and an API key to authenticate against the service. In this sample endpoint and key are strings holding the endpoint URL and the API Key. The API endpoint URL and API key can be found on the Deployments + Endpoint page once the model is deployed.

If you're using bash:

export AZURE_API_KEY="`<your-api-key>`"

If you're in powershell:

$Env:AZURE_API_KEY = "`<your-api-key>`"

If you're using Windows command prompt:

set AZURE_API_KEY = `<your-api-key>`

2. Run a basic code sample
   Paste the following into a shell

Note: Only base64 data is supported, document url or image url is not supported

Example for Document AI with base64 pdf
curl -X POST "https://eirik-m6up3a1y-swedencentral.services.ai.azure.com/providers/mistral/azure/ocr" 
  -H "Content-Type: application/json" 
  -H "Authorization: Bearer $AZURE_API_KEY" 
  -d '{
      "model": "mistral-document-ai-2505",
      "document": {
       "type": "document_url",
       "document_url": "data:application/pdf;base64,<content_of_base64_string>"
      },
      "include_image_base64": true
    }'

Example for Document AI with base64 image
curl -X POST "https://eirik-m6up3a1y-swedencentral.services.ai.azure.com/providers/mistral/azure/ocr" 
  -H "Content-Type: application/json" 
  -H "Authorization: Bearer $AZURE_API_KEY" 
  -d '{
      "model": "mistral-document-ai-2505",
      "document": {
       "type": "image_url",
       "image_url": "data:image/jpeg;base64,<content_of_base64_string>"
      },
      "include_image_base64": true
    }'

Example for Document AI with bbox annotation
curl -X POST "https://eirik-m6up3a1y-swedencentral.services.ai.azure.com/providers/mistral/azure/ocr" 
  -H "Content-Type: application/json" 
  -H "Authorization: Bearer $AZURE_API_KEY" 
  -d '{
      "model": "mistral-document-ai-2505",
      "document": {
       "type": "document_url",
       "document_url": "data:application/pdf;base64,<content_of_base64_string>"
      },
      "bbox_annotation_format": {
        "type": "json_schema",
        "json_schema": {
            "schema": {
                "properties": {
                    "document_type": {"title": "Document_Type", "description": "The type of the image.", "type": "string"},
                    "short_description": {"title": "Short_Description", "description": "A description in English describing the image.", "type": "string"},
                    "summary": {"title": "Summary", "description": "Summarize the image.", "type": "string"}
                },
                "required": ["document_type", "short_description", "summary"],
                "title": "BBOXAnnotation",
                "type": "object",
                "additionalProperties": false
            },
            "name": "document_annotation",
            "strict": true
        }
      },
      "include_image_base64": true
    }'

Example for Document AI with document annotation
curl -X POST "https://eirik-m6up3a1y-swedencentral.services.ai.azure.com/providers/mistral/azure/ocr" 
  -H "Content-Type: application/json" 
  -H "Authorization: Bearer $AZURE_API_KEY" 
  -d '{
      "model": "mistral-document-ai-2505",
      "document": {
       "type": "document_url",
       "document_url": "data:application/pdf;base64,<content_of_base64_string>"
      },
      "document_annotation_format": {
        "type": "json_schema",
        "json_schema": {
            "schema": {
                "properties": {
                    "language": {"title": "Language", "type": "string"},
                    "chapter_titles": {"title": "Chapter_Titles", "type": "string"},
                    "urls": {"title": "urls", "type": "string"}
                },
                "required": ["language", "chapter_titles", "urls"],
                "title": "DocumentAnnotation",
                "type": "object",
                "additionalProperties": false
            },
            "name": "document_annotation",
            "strict": true
        }
      },
      "include_image_base64": true
    }'
