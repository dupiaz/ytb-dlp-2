# -*- coding: utf-8 -*-
"""Cấu hình cho YouTube Analyzer V2."""

from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Config:
    """Cấu hình chung cho analyzer."""

    request_timeout: int = 30
    max_retries: int = 3
    retry_delay: float = 1.0
    output_dir: Path = field(default_factory=lambda: Path("."))
    default_languages: list[str] = field(default_factory=lambda: ["vi", "en"])
    log_level: str = "INFO"
    max_translation_languages: int = 5
    quiet: bool = False
    verbose: bool = False

    def __post_init__(self):
        self.output_dir = Path(self.output_dir)
        if not self.output_dir.exists():
            self.output_dir.mkdir(parents=True, exist_ok=True)
