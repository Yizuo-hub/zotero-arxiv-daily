"""Explicit manual smoke test; does not depend on a nonempty arXiv feed."""
from pathlib import Path
from html import escape
from hydra import compose, initialize_config_dir
from openai import OpenAI
from zotero_arxiv_daily.protocol import _request_llm
from zotero_arxiv_daily.utils import send_email


def main():
    with initialize_config_dir(version_base=None, config_dir=str(Path(__file__).resolve().parents[1] / "config")):
        config = compose(config_name="default")
    client = OpenAI(api_key=config.llm.api.key, base_url=config.llm.api.base_url, timeout=60, max_retries=1)
    result = _request_llm(client, config.llm, [
        {"role": "user", "content": "This is a service connectivity test. Reply in one short sentence confirming that text generation works."}
    ])
    if not result or not result.strip():
        raise RuntimeError("LLM returned an empty test response")
    print("LLM generation verified:", config.llm.generation_kwargs.model)
    html = (
        "<h1>arXiv 邮件推送：服务测试</h1>"
        "<p>这是一封修复验证邮件，不是每日论文推荐。</p>"
        "<p>模型接口已成功生成回复；这封邮件用于验证 SMTP 发信链路。</p>"
        "<p>模型：" + escape(config.llm.generation_kwargs.model) + "</p>"
        "<p>测试回复：" + escape(result) + "</p>"
    )
    send_email(config, html, subject="[服务测试] arXiv 邮件推送修复验证")
    print("Test email sent successfully")


if __name__ == "__main__":
    main()
