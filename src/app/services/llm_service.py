import httpx
from ..core.config import settings

class LMStudioClient:
    """
    An asynchronous client to interact with an LM Studio API endpoint.
    """
    def __init__(self):
        # We must ensure the URL is configured before the service can be used.
        if not settings.LM_STUDIO_API_URL:
            raise ValueError("LM_STUDIO_API_URL is not set in the environment. Please check your .env file.")
        
        self.base_url = settings.LM_STUDIO_API_URL
        # Using an async client is essential for a high-performance FastAPI application.
        # A timeout is a crucial safety measure to prevent our service from hanging.
        self.client = httpx.AsyncClient(timeout=60.0)

    async def test_connection(self) -> dict:
        """
        Checks if the LM Studio server is running and accessible.
        We check the /models endpoint as a reliable health check.
        """
        try:
            # Note: The models endpoint is typically at the base URL, not within the /v1 path.
            api_base = self.base_url.rsplit('/v1', 1)[0]
            response = await self.client.get(f"{api_base}/v1/models")
            response.raise_for_status() # Raises an exception for 4xx or 5xx status codes
            return {"status": "success", "data": response.json()}
        except httpx.RequestError as e:
            return {"status": "error", "message": f"Connection to LM Studio at {self.base_url} failed: {e}"}

    async def get_completion(self, prompt: str) -> dict:
        """
        Sends a prompt to the LLM and returns the generated response.
        """
        try:
            response = await self.client.post(
                f"{self.base_url}/chat/completions",
                json={
                    "model": "local-model", # This is often ignored by LM Studio but required by the API spec
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.1, # Low temperature for predictable, deterministic responses
                }
            )
            response.raise_for_status()
            # Safely extract the content from the response
            content = response.json()["choices"][0]["message"]["content"]
            return {"status": "success", "data": content}
        except httpx.RequestError as e:
            return {"status": "error", "message": f"Request to LLM failed: {e}"}
        except (KeyError, IndexError) as e:
            # This handles cases where the LLM API returns an unexpected structure
            return {"status": "error", "message": f"Invalid response structure from LLM API: {e}"}

# We create a single, shared instance of the client for our entire application to use.
# This is an efficient pattern that reuses the connection pool.
llm_client = LMStudioClient()