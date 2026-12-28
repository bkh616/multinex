# -*- coding: utf-8 -*-
"""可选的大模型后端（OpenAI 兼容接口，默认接阿里云百炼 DashScope）。

- API key 只从环境变量读取（或 agent/.env，已在 .gitignore 中），不写进代码和日志。
- 没有 key 或调用失败时返回 None，上层自动回退到纯抽取式流程。
"""
import os
import time

import requests


def load_env_file(path):
    if not os.path.exists(path):
        return
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, val = line.split("=", 1)
                os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))
    except Exception:  # noqa: BLE001
        pass


class LLMClient:
    def __init__(self, cfg, base_dir, log=print):
        self.cfg = cfg.get("llm", {}) or {}
        self.log = log
        load_env_file(os.path.join(base_dir, ".env"))
        env_name = self.cfg.get("api_key_env", "DASHSCOPE_API_KEY")
        self.api_key = os.environ.get(env_name, "")
        self.base_url = (self.cfg.get("base_url") or "").rstrip("/")
        self.model = self.cfg.get("model", "")
        self.timeout = int(self.cfg.get("timeout", 120))
        self.temperature = float(self.cfg.get("temperature", 0.3))
        self.max_tokens = int(self.cfg.get("max_tokens", 2000))
        self.enabled = bool(self.cfg.get("enabled", False) and self.api_key and self.base_url and self.model)
        if self.cfg.get("enabled", False) and not self.api_key:
            self.log(f"[warn] LLM 已启用但未找到环境变量 {env_name}，将回退到抽取式模式")
        if self.enabled:
            self.log(f"[llm] 启用大模型后端：{self.model} @ {self.base_url}")

    def chat(self, system, user, max_tokens=None, retries=2):
        if not self.enabled:
            return None
        url = self.base_url + "/chat/completions"
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": self.temperature,
            "max_tokens": int(max_tokens or self.max_tokens),
        }
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        for attempt in range(retries + 1):
            try:
                r = requests.post(url, json=payload, headers=headers, timeout=self.timeout)
                if r.status_code == 200:
                    d = r.json()
                    msg = (d.get("choices") or [{}])[0].get("message") or {}
                    content = (msg.get("content") or "").strip()
                    if content:
                        return content
                    self.log("[warn] LLM 返回空 content（推理 token 占满 max_tokens），加倍 max_tokens 重试")
                    payload["max_tokens"] = min(int(payload["max_tokens"]) * 2, 6000)
                else:
                    self.log(f"[warn] LLM HTTP {r.status_code}: {r.text[:160]}")
            except Exception as exc:  # noqa: BLE001
                self.log(f"[warn] LLM error: {exc} (attempt {attempt + 1})")
            time.sleep(3 * (attempt + 1))
        return None
