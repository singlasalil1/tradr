"""
Anthropic Claude LLM provider implementation.
"""

import logging
import json
import time
from typing import Dict, Any, Optional, List

try:
    from langchain_anthropic import ChatAnthropic
    LANGCHAIN_ANTHROPIC_AVAILABLE = True
except ImportError:
    LANGCHAIN_ANTHROPIC_AVAILABLE = False

from ..interfaces.analyzer_interface import ILLMProvider
from ..interfaces.config_interface import IConfigurable

logger = logging.getLogger(__name__)


class AnthropicLLMProvider(ILLMProvider, IConfigurable):
    """
    Anthropic Claude LLM provider implementation using LangChain.
    Provides structured and unstructured text generation capabilities.
    """
    
    def __init__(
        self,
        api_key: str,
        model: str = "claude-3-sonnet-20240229",
        config: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize Anthropic LLM provider.
        
        Args:
            api_key: Anthropic API key
            model: Claude model to use
            config: Additional configuration
        """
        if not LANGCHAIN_ANTHROPIC_AVAILABLE:
            raise ImportError("langchain-anthropic is required. Install with: pip install langchain-anthropic")
        
        self._api_key = api_key
        self._model = model
        self._config = config or {}
        
        # Initialize ChatAnthropic client
        try:
            self._client = ChatAnthropic(
                api_key=api_key,
                model=model,
                temperature=self._config.get('temperature', 0.1),
                max_tokens=self._config.get('max_tokens', 4000)
            )
            
            # Rate limiting info
            self._rate_limits = {
                'requests_per_minute': self._config.get('requests_per_minute', 50),
                'tokens_per_minute': self._config.get('tokens_per_minute', 100000),
                'requests_per_day': self._config.get('requests_per_day', 1000)
            }
            
            # Statistics
            self._stats = {
                'total_requests': 0,
                'successful_requests': 0,
                'failed_requests': 0,
                'total_tokens_used': 0,
                'average_response_time_ms': 0.0,
                'last_request_time': None
            }
            
            logger.info(f"Initialized Anthropic LLM provider with model {model}")
            
        except Exception as e:
            logger.error(f"Failed to initialize Anthropic client: {e}")
            raise
    
    # ILLMProvider implementation
    def get_provider_name(self) -> str:
        """Return the name of the LLM provider."""
        return f"anthropic_claude_{self._model}"
    
    def generate_response(
        self,
        prompt: str,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        **kwargs
    ) -> str:
        """
        Generate a response using Claude.
        
        Args:
            prompt: Input prompt for the model
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            **kwargs: Additional parameters
            
        Returns:
            Generated response text
        """
        start_time = time.time()
        
        try:
            # Validate prompt
            if not self.validate_prompt(prompt):
                raise ValueError("Prompt exceeds maximum context length or is invalid")
            
            # Prepare parameters
            generation_params = {}
            if temperature is not None:
                generation_params['temperature'] = temperature
            if max_tokens is not None:
                generation_params['max_tokens'] = max_tokens
            
            # Update client parameters if provided
            if generation_params:
                self._client = self._client.bind(**generation_params)
            
            # Generate response
            logger.debug(f"Generating response for prompt length: {len(prompt)}")
            
            messages = [{"role": "human", "content": prompt}]
            response = self._client.invoke(messages)
            
            response_text = response.content if hasattr(response, 'content') else str(response)
            
            # Update statistics
            response_time_ms = (time.time() - start_time) * 1000
            self._update_stats(True, response_time_ms, len(prompt), len(response_text))
            
            logger.debug(f"Generated response in {response_time_ms:.1f}ms")
            
            return response_text
            
        except Exception as e:
            response_time_ms = (time.time() - start_time) * 1000
            self._update_stats(False, response_time_ms, len(prompt), 0)
            
            logger.error(f"Response generation failed: {e}")
            raise
    
    def generate_structured_response(
        self,
        prompt: str,
        response_schema: Dict[str, Any],
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate a structured response (JSON) using Claude.
        
        Args:
            prompt: Input prompt for the model
            response_schema: Expected response schema
            **kwargs: Additional parameters
            
        Returns:
            Structured response as dictionary
        """
        # Enhance prompt to request JSON format
        schema_description = self._format_schema_description(response_schema)
        
        structured_prompt = f"""{prompt}

Please respond with a valid JSON object that follows this schema:
{schema_description}

Response (JSON only, no additional text):"""
        
        try:
            # Generate response
            response_text = self.generate_response(structured_prompt, **kwargs)
            
            # Extract JSON from response
            json_response = self._extract_json_from_response(response_text)
            
            # Validate against schema (basic validation)
            self._validate_json_response(json_response, response_schema)
            
            return json_response
            
        except Exception as e:
            logger.error(f"Structured response generation failed: {e}")
            # Return default structure based on schema
            return self._create_default_response(response_schema)
    
    def is_available(self) -> bool:
        """Check if the LLM provider is currently available."""
        try:
            # Simple test request
            test_response = self._client.invoke([{"role": "human", "content": "Hello"}])
            return test_response is not None
        except Exception as e:
            logger.error(f"Availability check failed: {e}")
            return False
    
    def get_rate_limits(self) -> Dict[str, Any]:
        """Get rate limiting information for this provider."""
        return self._rate_limits.copy()
    
    def estimate_tokens(self, text: str) -> int:
        """Estimate token count for given text."""
        # Claude's tokenization is roughly 1 token per 4 characters
        return len(text) // 4
    
    def get_max_context_length(self) -> int:
        """Get maximum context length for this provider."""
        # Claude-3 models have different context lengths
        model_context_lengths = {
            'claude-3-opus-20240229': 200000,
            'claude-3-sonnet-20240229': 200000,
            'claude-3-haiku-20240307': 200000,
            'claude-3-5-sonnet-20241022': 200000
        }
        
        return model_context_lengths.get(self._model, 200000)
    
    # IConfigurable implementation
    def configure(self, config: Dict[str, Any]) -> None:
        """Configure the LLM provider."""
        self._config.update(config)
        
        # Update client if needed
        client_params = {}
        if 'temperature' in config:
            client_params['temperature'] = config['temperature']
        if 'max_tokens' in config:
            client_params['max_tokens'] = config['max_tokens']
        
        if client_params:
            self._client = self._client.bind(**client_params)
        
        logger.info("Anthropic LLM provider configuration updated")
    
    def get_configuration(self) -> Dict[str, Any]:
        """Get current configuration."""
        config = self._config.copy()
        config['model'] = self._model
        config['provider'] = self.get_provider_name()
        return config
    
    def validate_configuration(self, config: Dict[str, Any]) -> List[str]:
        """Validate configuration and return list of issues."""
        issues = []
        
        if 'temperature' in config:
            temp = config['temperature']
            if not 0 <= temp <= 1:
                issues.append("Temperature must be between 0 and 1")
        
        if 'max_tokens' in config:
            max_tokens = config['max_tokens']
            if max_tokens <= 0 or max_tokens > 8192:
                issues.append("Max tokens must be between 1 and 8192")
        
        return issues
    
    # Helper methods
    def _format_schema_description(self, schema: Dict[str, Any]) -> str:
        """Format JSON schema into human-readable description."""
        try:
            return json.dumps(schema, indent=2)
        except Exception:
            return str(schema)
    
    def _extract_json_from_response(self, response_text: str) -> Dict[str, Any]:
        """Extract JSON object from response text."""
        response_text = response_text.strip()
        
        # Try to find JSON block
        start_markers = ['{', '[']
        end_markers = ['}', ']']
        
        for start_marker, end_marker in zip(start_markers, end_markers):
            start_idx = response_text.find(start_marker)
            if start_idx != -1:
                # Find matching end marker
                end_idx = response_text.rfind(end_marker)
                if end_idx != -1 and end_idx > start_idx:
                    json_text = response_text[start_idx:end_idx + 1]
                    try:
                        return json.loads(json_text)
                    except json.JSONDecodeError:
                        continue
        
        # If no valid JSON found, try parsing the entire response
        try:
            return json.loads(response_text)
        except json.JSONDecodeError as e:
            raise ValueError(f"Could not extract valid JSON from response: {e}")
    
    def _validate_json_response(
        self,
        response: Dict[str, Any],
        schema: Dict[str, Any]
    ) -> None:
        """Perform basic validation of JSON response against schema."""
        if 'properties' in schema:
            required_fields = schema.get('required', [])
            
            for field in required_fields:
                if field not in response:
                    logger.warning(f"Required field '{field}' missing from response")
    
    def _create_default_response(self, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Create default response structure based on schema."""
        default_response = {}
        
        if 'properties' in schema:
            for field, field_schema in schema['properties'].items():
                field_type = field_schema.get('type', 'string')
                
                if field_type == 'string':
                    default_response[field] = ''
                elif field_type == 'number':
                    default_response[field] = 0.0
                elif field_type == 'integer':
                    default_response[field] = 0
                elif field_type == 'boolean':
                    default_response[field] = False
                elif field_type == 'array':
                    default_response[field] = []
                elif field_type == 'object':
                    default_response[field] = {}
        
        return default_response
    
    def _update_stats(
        self,
        success: bool,
        response_time_ms: float,
        input_tokens: int,
        output_tokens: int
    ) -> None:
        """Update usage statistics."""
        self._stats['total_requests'] += 1
        self._stats['last_request_time'] = time.time()
        
        if success:
            self._stats['successful_requests'] += 1
        else:
            self._stats['failed_requests'] += 1
        
        # Update token usage
        total_tokens = input_tokens + output_tokens
        self._stats['total_tokens_used'] += total_tokens
        
        # Update average response time
        current_avg = self._stats['average_response_time_ms']
        total_requests = self._stats['total_requests']
        
        new_avg = ((current_avg * (total_requests - 1)) + response_time_ms) / total_requests
        self._stats['average_response_time_ms'] = new_avg
    
    # Public utility methods
    def get_usage_statistics(self) -> Dict[str, Any]:
        """Get usage statistics for this provider."""
        stats = self._stats.copy()
        
        # Calculate success rate
        total = stats['total_requests']
        if total > 0:
            stats['success_rate_percent'] = (stats['successful_requests'] / total) * 100
        else:
            stats['success_rate_percent'] = 0.0
        
        # Format last request time
        if stats['last_request_time']:
            stats['last_request_time'] = time.strftime(
                '%Y-%m-%d %H:%M:%S',
                time.localtime(stats['last_request_time'])
            )
        
        return stats
    
    def reset_statistics(self) -> None:
        """Reset usage statistics."""
        self._stats = {
            'total_requests': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'total_tokens_used': 0,
            'average_response_time_ms': 0.0,
            'last_request_time': None
        }
        logger.info("Usage statistics reset")
    
    def __str__(self) -> str:
        """String representation."""
        return f"AnthropicLLMProvider(model={self._model}, requests={self._stats['total_requests']})"