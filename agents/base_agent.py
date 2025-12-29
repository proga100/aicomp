"""
Base Agent Class - Foundation for all AI agents in the system
"""

import os
import yaml
import logging
import time
from datetime import datetime
from typing import Dict, Any, List, Optional
from abc import ABC, abstractmethod
from anthropic import Anthropic
from openai import OpenAI
import google.generativeai as genai

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


class BaseAgent(ABC):
    """
    Abstract base class for all AI agents.
    Provides common functionality: LLM access, logging, configuration, etc.
    """

    def __init__(self, agent_name: str, config_path: str = "config/config.yaml"):
        self.agent_name = agent_name
        self.logger = logging.getLogger(agent_name)
        self.config = self._load_config(config_path)
        self.clients = self._initialize_clients()
        self.execution_history: List[Dict[str, Any]] = []

    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        try:
            with open(config_path, 'r') as f:
                config = yaml.safe_load(f)
            self.logger.info(f"Configuration loaded successfully")
            return config
        except FileNotFoundError:
            self.logger.error(f"Config file not found: {config_path}")
            self.logger.info("Please copy config.example.yaml to config.yaml and configure it")
            raise
        except Exception as e:
            self.logger.error(f"Error loading config: {e}")
            raise

    def _initialize_clients(self) -> Dict[str, Any]:
        """Initialize AI model clients"""
        clients = {}

        # Initialize Anthropic (Claude)
        if anthropic_key := self.config.get('ai_models', {}).get('primary', {}).get('api_key'):
            if anthropic_key != "YOUR_ANTHROPIC_API_KEY":
                clients['anthropic'] = Anthropic(api_key=anthropic_key)
                self.logger.info("Anthropic client initialized")

        # Initialize OpenAI
        if openai_key := self.config.get('ai_models', {}).get('secondary', {}).get('api_key'):
            if openai_key != "YOUR_OPENAI_API_KEY":
                clients['openai'] = OpenAI(api_key=openai_key)
                self.logger.info("OpenAI client initialized")

        # Initialize Google Gemini
        if gemini_key := self.config.get('ai_models', {}).get('gemini', {}).get('api_key'):
            if gemini_key != "YOUR_GEMINI_API_KEY":
                genai.configure(api_key=gemini_key)
                clients['gemini'] = genai
                self.logger.info("Gemini client initialized")

        if not clients:
            self.logger.warning("No AI clients initialized. Please configure API keys.")

        return clients

    def call_llm(
        self,
        prompt: str,
        model: str = "primary",
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Call LLM with the given prompt.

        Args:
            prompt: The user prompt
            model: "primary", "secondary", "gemini", or "cost_optimization"
            system_prompt: Optional system prompt
            temperature: Optional temperature override
            max_tokens: Optional max tokens override

        Returns:
            LLM response as string
        """
        model_config = self.config['ai_models'][model]
        provider = model_config['provider']
        model_name = model_config['model']
        temp = temperature or model_config['temperature']
        tokens = max_tokens or model_config['max_tokens']

        try:
            if provider == "anthropic":
                messages = [{"role": "user", "content": prompt}]
                kwargs = {
                    "model": model_name,
                    "max_tokens": tokens,
                    "temperature": temp,
                    "messages": messages
                }
                if system_prompt:
                    kwargs["system"] = system_prompt

                response = self.clients['anthropic'].messages.create(**kwargs)
                result = response.content[0].text

            elif provider == "openai":
                messages = []
                if system_prompt:
                    messages.append({"role": "system", "content": system_prompt})
                messages.append({"role": "user", "content": prompt})

                response = self.clients['openai'].chat.completions.create(
                    model=model_name,
                    messages=messages,
                    temperature=temp,
                    max_tokens=tokens
                )
                result = response.choices[0].message.content

            elif provider == "google":
                # Combine system prompt with user prompt for Gemini
                full_prompt = prompt
                if system_prompt:
                    full_prompt = f"{system_prompt}\n\n{prompt}"

                gemini_model = self.clients['gemini'].GenerativeModel(model_name)
                response = gemini_model.generate_content(
                    full_prompt,
                    generation_config=genai.types.GenerationConfig(
                        temperature=temp,
                        max_output_tokens=tokens
                    )
                )
                result = response.text

            else:
                raise ValueError(f"Unknown provider: {provider}")

            self.logger.debug(f"LLM call successful ({model_name})")

            # Rate limiting: Add delay to avoid quota issues
            # Gemini free tier: 15 RPM, so wait 4 seconds between calls
            if provider == "google":
                time.sleep(4)
            else:
                time.sleep(1)

            return result

        except Exception as e:
            self.logger.error(f"LLM call failed: {e}")
            raise

    def log_execution(self, task: str, status: str, details: Dict[str, Any]):
        """Log agent execution for monitoring and debugging"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent": self.agent_name,
            "task": task,
            "status": status,
            "details": details
        }
        self.execution_history.append(log_entry)
        self.logger.info(f"Task: {task} | Status: {status}")

    @abstractmethod
    def execute(self, task_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main execution method - must be implemented by each agent.

        Args:
            task_params: Parameters for the task

        Returns:
            Dict with execution results
        """
        pass

    def get_execution_history(self) -> List[Dict[str, Any]]:
        """Return execution history for monitoring"""
        return self.execution_history

    def reset_history(self):
        """Clear execution history"""
        self.execution_history = []
        self.logger.info("Execution history reset")
