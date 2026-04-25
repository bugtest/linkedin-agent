"""Template loader and variable substitution engine."""

import os
import yaml
import random
import re
from typing import Any


class TemplateEngine:
    def __init__(self, templates_dir: str = "./templates"):
        self.templates_dir = templates_dir
        self._load_templates()

    def _load_templates(self):
        self.connection_requests = self._load_yaml("connection_request.yaml")
        self.follow_ups = [
            self._load_yaml("follow_up_1.yaml"),
            self._load_yaml("follow_up_2.yaml"),
            self._load_yaml("follow_up_3.yaml"),
        ]
        self.comment_templates = self._load_yaml("comment_templates.yaml")

    def _load_yaml(self, filename: str) -> Any:
        path = os.path.join(self.templates_dir, filename)
        if not os.path.exists(path):
            return []
        with open(path, "r") as f:
            data = yaml.safe_load(f)
            if isinstance(data, list):
                return data
            return [data]

    def get_connection_request_variants(self) -> list[str]:
        return self.connection_requests or [
            "Hi {first_name}, I help SaaS founders in the CRM space build more efficient outbound pipelines. Given {company}'s position in the market, I think there could be real alignment. Open to a quick conversation? Best, {your_name}"
        ]

    def get_random_connection_request(self) -> str:
        variants = self.get_connection_request_variants()
        return random.choice(variants)

    def get_follow_up(self, stage: int) -> str:
        idx = min(stage - 1, len(self.follow_ups) - 1)
        fu = self.follow_ups[idx]
        return fu.get("message", "") if isinstance(fu, dict) else str(fu)

    def get_comment_templates(self) -> list[dict]:
        return self.comment_templates or []

    def personalize(self, template: str, variables: dict) -> str:
        result = template
        for key, value in variables.items():
            result = result.replace(f"{{{key}}}", str(value))
        result = re.sub(r"\{[^}]+\}", "", result)
        return result.strip()

    def reload(self):
        self._load_templates()