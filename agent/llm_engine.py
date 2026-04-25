"""LLM text generation engine for personalization and content creation."""

import os
import re
from typing import Optional


class LLMEngine:
    def __init__(self, provider: str = "openai", model: str = "gpt-4", api_key: str = ""):
        self.provider = provider
        self.model = model
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY", "")
        self._client = None

    def _get_client(self):
        if self._client:
            return self._client
        if self.provider == "openai":
            from openai import OpenAI
            self._client = OpenAI(api_key=self.api_key)
        elif self.provider == "anthropic":
            import anthropic
            self._client = anthropic.Anthropic(api_key=self.api_key)
        return self._client

    def personalize(self, template: str, variables: dict) -> str:
        result = template
        for key, value in variables.items():
            result = result.replace(f"{{{key}}}", str(value))
        result = re.sub(r"\{[^}]+\}", "", result)
        return result.strip()

    def generate_personalized_message(
        self,
        template: str,
        variables: dict,
        tone: str = "formal, punchy, value-first"
    ) -> str:
        base_message = self.personalize(template, variables)
        return base_message

    def generate_comment(
        self,
        prospect_name: str,
        company: str,
        post_excerpt: str = "",
        trigger: str = "default"
    ) -> str:
        prompt = (
            f"Write a short, formal LinkedIn comment in a value-first voice. "
            f"The prospect is {prospect_name} at {company}. "
            f"Post excerpt: {post_excerpt[:200] if post_excerpt else 'General post'}. "
            f"Keep it under 100 characters, opinionated, professional."
        )
        return self._call_llm(prompt)

    def generate_outreach_angles(
        self,
        keywords: list[str],
        competitor_intel: str
    ) -> list[str]:
        prompt = (
            f"Based on these keywords: {', '.join(keywords)}. "
            f"And this competitor intel: {competitor_intel[:500]}. "
            f"Generate 5 talking points for a LinkedIn outreach message to SaaS CRM founders. "
            f"Each should be 1-2 sentences, formal, and value-focused."
        )
        response = self._call_llm(prompt)
        return [line.strip() for line in response.split("\n") if line.strip()]

    def _call_llm(self, prompt: str, max_tokens: int = 150) -> str:
        if not self.api_key:
            return prompt

        if self.provider == "openai":
            client = self._get_client()
            response = client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=0.7
            )
            return response.choices[0].message.content
        elif self.provider == "anthropic":
            client = self._get_client()
            response = client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text
        return prompt