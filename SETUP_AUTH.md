# Setting Up Authentication for Chunking Service Integration

The retriever service needs an authentication token to call the chunking service APIs.

## Quick Fix:

Set the `CHUNKING_SERVICE_AUTH_TOKEN` environment variable with your auth token:

```bash
export CHUNKING_SERVICE_AUTH_TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ1XzI2YWExYjEwMzAiLCJpYXQiOjE3NjM0MzE0OTYsImV4cCI6MTc2MzQ3NDY5Nn0.7PT-HIcdvlnekPnH4L1234xNlosBDYMgFJvm7voSFf0"
```

Then restart the retriever service.

## For Docker:

Add to your `.env` file or docker-compose.yml:

```yaml
environment:
  - CHUNKING_SERVICE_AUTH_TOKEN=your_token_here
```

## Get a New Token:

If you need a new token, call:
```bash
curl http://localhost:8000/auth/dev-token?sub=u_your_user_id
```

Or use the token from the demo page (it's already set in full_demo.html).





