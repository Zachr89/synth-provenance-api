import httpx
from app.config import settings

async def call_provider(provider: str, model: str, input_params: dict) -> str:
    """
    Call the AI model provider and return the output URL
    
    This is a simplified implementation. In production, you'd handle:
    - Async polling for long-running generations
    - Error handling and retries
    - Provider-specific response parsing
    """
    
    if provider == "replicate":
        return await call_replicate(model, input_params)
    elif provider == "huggingface":
        return await call_huggingface(model, input_params)
    elif provider == "openai":
        return await call_openai(model, input_params)
    elif provider == "local":
        return await call_local(model, input_params)
    else:
        raise ValueError(f"Unsupported provider: {provider}")

async def call_replicate(model: str, input_params: dict) -> str:
    """Call Replicate API"""
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            "https://api.replicate.com/v1/predictions",
            headers={
                "Authorization": f"Token {settings.REPLICATE_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "version": model,
                "input": input_params
            }
        )
        response.raise_for_status()
        
        prediction = response.json()
        prediction_id = prediction["id"]
        
        # Poll for completion (simplified)
        for _ in range(60):  # 60 attempts, 2 seconds apart = 2 minutes max
            await asyncio.sleep(2)
            
            status_response = await client.get(
                f"https://api.replicate.com/v1/predictions/{prediction_id}",
                headers={"Authorization": f"Token {settings.REPLICATE_API_KEY}"}
            )
            status_response.raise_for_status()
            
            result = status_response.json()
            if result["status"] == "succeeded":
                output = result["output"]
                # Output might be a list or a single URL
                return output[0] if isinstance(output, list) else output
            elif result["status"] == "failed":
                raise Exception(f"Generation failed: {result.get('error')}")
        
        raise Exception("Generation timed out")

async def call_huggingface(model: str, input_params: dict) -> str:
    """Call HuggingFace Inference API"""
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            f"https://api-inference.huggingface.co/models/{model}",
            headers={
                "Authorization": f"Bearer {settings.HUGGINGFACE_API_KEY}"
            },
            json={"inputs": input_params.get("prompt", "")}
        )
        response.raise_for_status()
        
        # HF returns image bytes directly for some models
        # In production, you'd save this to cloud storage and return the URL
        # For now, return a placeholder
        return f"https://example.com/generated/{model.replace('/', '-')}.png"

async def call_openai(model: str, input_params: dict) -> str:
    """Call OpenAI API (DALL-E)"""
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            "https://api.openai.com/v1/images/generations",
            headers={
                "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": model,
                "prompt": input_params.get("prompt", ""),
                "n": 1,
                "size": input_params.get("size", "1024x1024")
            }
        )
        response.raise_for_status()
        
        result = response.json()
        return result["data"][0]["url"]

async def call_local(model: str, input_params: dict) -> str:
    """Call local model endpoint (ComfyUI, A1111, etc.)"""
    # This would connect to your local inference server
    # For now, return a mock URL
    return f"https://example.com/local/{model}.png"

import asyncio  # Add this import at the top
