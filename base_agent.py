"""
Base Agent Class for STEM Agent Framework
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, field
import json
import base64
from pathlib import Path

# Import anthropic for Claude API
try:
    from anthropic import Anthropic
    HAS_ANTHROPIC = True
except ImportError:
    HAS_ANTHROPIC = False

# Import openai for GPT API
try:
    from openai import OpenAI
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False

import config


@dataclass
class Message:
    """Represents a message in the conversation"""
    role: str  # "user" or "assistant"
    content: str
    images: List[str] = field(default_factory=list)  # Base64 encoded images
    tool_calls: List[Dict] = field(default_factory=list)
    tool_results: List[Dict] = field(default_factory=list)


@dataclass
class ToolResult:
    """Result from a tool execution"""
    success: bool
    output: Any
    error: Optional[str] = None
    visualization: Optional[str] = None  # Path to generated visualization


class BaseAgent(ABC):
    """Abstract base class for all STEM agents"""
    
    def __init__(
        self,
        name: str,
        description: str,
        system_prompt: str,
        tools: List[str],
        model: str = None
    ):
        self.name = name
        self.description = description
        self.system_prompt = system_prompt
        self.available_tools = tools
        self.model = model or config.DEFAULT_MODEL
        self.conversation_history: List[Message] = []
        self.tools_registry: Dict[str, Callable] = {}
        
        # Initialize LLM client
        self._init_client()
        
        # Register tools
        self._register_tools()
    
    def _init_client(self):
        """Initialize the LLM client based on model selection"""
        if "claude" in self.model.lower() and HAS_ANTHROPIC:
            self.client = Anthropic(api_key=config.ANTHROPIC_API_KEY)
            self.client_type = "anthropic"
        elif HAS_OPENAI:
            self.client = OpenAI(api_key=config.OPENAI_API_KEY)
            self.client_type = "openai"
        else:
            raise ValueError("No valid LLM client available. Please install anthropic or openai package.")
    
    @abstractmethod
    def _register_tools(self):
        """Register available tools for this agent"""
        pass
    
    def register_tool(self, name: str, func: Callable):
        """Register a tool function"""
        self.tools_registry[name] = func
    
    def encode_image(self, image_path: str) -> str:
        """Encode an image file to base64"""
        with open(image_path, "rb") as f:
            return base64.standard_b64encode(f.read()).decode("utf-8")
    
    def add_image_to_message(self, image_path: str, media_type: str = "image/png") -> Dict:
        """Create an image content block for multimodal input"""
        base64_image = self.encode_image(image_path)
        if self.client_type == "anthropic":
            return {
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": media_type,
                    "data": base64_image
                }
            }
        else:  # OpenAI format
            return {
                "type": "image_url",
                "image_url": {
                    "url": f"data:{media_type};base64,{base64_image}"
                }
            }
    
    def execute_tool(self, tool_name: str, **kwargs) -> ToolResult:
        """Execute a registered tool"""
        if tool_name not in self.tools_registry:
            return ToolResult(
                success=False,
                output=None,
                error=f"Tool '{tool_name}' not found. Available tools: {list(self.tools_registry.keys())}"
            )
        
        try:
            result = self.tools_registry[tool_name](**kwargs)
            return ToolResult(success=True, output=result)
        except Exception as e:
            return ToolResult(success=False, output=None, error=str(e))
    
    def _build_messages_anthropic(self) -> List[Dict]:
        """Build message list for Anthropic API"""
        messages = []
        for msg in self.conversation_history:
            content = []
            
            # Add text content
            if msg.content:
                content.append({"type": "text", "text": msg.content})
            
            # Add images
            for img_data in msg.images:
                content.append(img_data)
            
            # Add tool results
            if msg.tool_results:
                for result in msg.tool_results:
                    content.append({
                        "type": "tool_result",
                        "tool_use_id": result["tool_use_id"],
                        "content": str(result["content"])
                    })
            
            messages.append({"role": msg.role, "content": content})
        
        return messages
    
    def _build_messages_openai(self) -> List[Dict]:
        """Build message list for OpenAI API"""
        messages = []
        for msg in self.conversation_history:
            message = {"role": msg.role}
            
            if msg.images:
                content = [{"type": "text", "text": msg.content}]
                for img_data in msg.images:
                    content.append(img_data)
                message["content"] = content
            else:
                message["content"] = msg.content
            
            messages.append(message)
        
        return messages
    
    def _get_tool_definitions_anthropic(self) -> List[Dict]:
        """Get tool definitions in Anthropic format"""
        # This should be overridden by subclasses with specific tool schemas
        return []
    
    def _get_tool_definitions_openai(self) -> List[Dict]:
        """Get tool definitions in OpenAI format"""
        # This should be overridden by subclasses with specific tool schemas
        return []
    
    def chat(self, user_input: str, images: List[str] = None) -> str:
        """
        Send a message and get a response
        
        Args:
            user_input: Text input from user
            images: List of image file paths for multimodal input
            
        Returns:
            Assistant's response text
        """
        # Create user message
        user_message = Message(role="user", content=user_input)
        
        # Add images if provided
        if images:
            for img_path in images:
                img_content = self.add_image_to_message(img_path)
                user_message.images.append(img_content)
        
        self.conversation_history.append(user_message)
        
        # Get response from LLM
        if self.client_type == "anthropic":
            response = self._chat_anthropic()
        else:
            response = self._chat_openai()
        
        # Add assistant response to history
        assistant_message = Message(role="assistant", content=response)
        self.conversation_history.append(assistant_message)
        
        return response
    
    def _chat_anthropic(self) -> str:
        """Get response from Anthropic Claude"""
        messages = self._build_messages_anthropic()
        tools = self._get_tool_definitions_anthropic()
        
        kwargs = {
            "model": self.model,
            "max_tokens": config.MAX_TOKENS,
            "system": self.system_prompt,
            "messages": messages
        }
        
        if tools:
            kwargs["tools"] = tools
        
        response = self.client.messages.create(**kwargs)
        
        # Handle tool calls if present
        if response.stop_reason == "tool_use":
            return self._handle_tool_calls_anthropic(response)
        
        # Extract text response
        return response.content[0].text
    
    def _chat_openai(self) -> str:
        """Get response from OpenAI GPT"""
        messages = self._build_messages_openai()
        tools = self._get_tool_definitions_openai()
        
        kwargs = {
            "model": self.model,
            "max_tokens": config.MAX_TOKENS,
            "messages": [
                {"role": "system", "content": self.system_prompt}
            ] + messages
        }
        
        if tools:
            kwargs["tools"] = tools
        
        response = self.client.chat.completions.create(**kwargs)
        
        # Handle tool calls if present
        if response.choices[0].finish_reason == "tool_calls":
            return self._handle_tool_calls_openai(response)
        
        return response.choices[0].message.content
    
    def _handle_tool_calls_anthropic(self, response) -> str:
        """Handle tool calls from Anthropic response"""
        tool_results = []
        
        for content_block in response.content:
            if content_block.type == "tool_use":
                tool_name = content_block.name
                tool_args = content_block.input
                tool_id = content_block.id
                
                result = self.execute_tool(tool_name, **tool_args)
                
                tool_results.append({
                    "tool_use_id": tool_id,
                    "content": result.output if result.success else f"Error: {result.error}"
                })
        
        # Add tool results to conversation
        assistant_message = Message(
            role="assistant",
            content="",
            tool_results=tool_results
        )
        self.conversation_history.append(assistant_message)
        
        # Continue conversation
        return self._chat_anthropic()
    
    def _handle_tool_calls_openai(self, response) -> str:
        """Handle tool calls from OpenAI response"""
        tool_calls = response.choices[0].message.tool_calls
        tool_results = []
        
        for tool_call in tool_calls:
            tool_name = tool_call.function.name
            tool_args = json.loads(tool_call.function.arguments)
            
            result = self.execute_tool(tool_name, **tool_args)
            
            tool_results.append({
                "tool_call_id": tool_call.id,
                "output": result.output if result.success else f"Error: {result.error}"
            })
        
        # Continue conversation with tool results
        # ... implementation for OpenAI tool handling
        return str(tool_results)
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
    
    def get_history(self) -> List[Message]:
        """Get conversation history"""
        return self.conversation_history
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name='{self.name}', model='{self.model}')"