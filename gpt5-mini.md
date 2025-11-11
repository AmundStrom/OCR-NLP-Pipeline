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

curl -X POST "https://eirik-m6up3a1y-swedencentral.openai.azure.com/openai/responses?api-version=2025-04-01-preview" 
    -H "Content-Type: application/json"
    -H "Authorization: Bearer $AZURE_API_KEY"
    -d '{
        "messages": [
            {
                "role": "user",
                "content": "I am going to Paris, what should I see?"
            }
        ],
        "max_completion_tokens": 16384,
        "model": "gpt-5-mini"
    }'

3. Explore more samples
   Run a multi-turn conversation
   Call the chat completion API and pass the chat history:

curl -X POST "https://eirik-m6up3a1y-swedencentral.openai.azure.com/openai/responses?api-version=2025-04-01-preview" 
    -H "Content-Type: application/json"
    -H "Authorization: Bearer $AZURE_API_KEY"
    -d '{
        "messages": [
            {
                "role": "user",
                "content": "I am going to Paris, what should I see?"
            },
            {
                "role": "assistant",
                "content": "Paris, the capital of France, is known for its stunning architecture, art museums, historical landmarks, and romantic atmosphere. Here are some of the top attractions to see in Paris:\n\n1. The Eiffel Tower: The iconic Eiffel Tower is one of the most recognizable landmarks in the world and offers breathtaking views of the city.\n2. The Louvre Museum: The Louvre is one of the worlds largest and most famous museums, housing an impressive collection of art and artifacts, including the Mona Lisa.\n3. Notre-Dame Cathedral: This beautiful cathedral is one of the most famous landmarks in Paris and is known for its Gothic architecture and stunning stained glass windows.\n\nThese are just a few of the many attractions that Paris has to offer. With so much to see and do, its no wonder that Paris is one of the most popular tourist destinations in the world."
            },
            {
                "role": "user",
                "content": "What is so great about #1?"
            }
        ],
        "max_completion_tokens": 16384,
        "model": "gpt-5-mini"
    }'
