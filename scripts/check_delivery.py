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
    llm_error = None
    try:
        result = _request_llm(client, config.llm, [
            {"role": "user", "content": "This is a service connectivity test. Reply in one short sentence confirming that text generation works."}
        ])
        if not result or not result.strip():
            raise RuntimeError("LLM returned an empty test response")
        print("LLM generation verified:", config.llm.generation_kwargs.model)
        status = "模型接口已成功生成回复。"
    except Exception as exc:
        llm_error = exc
        status = "模型调用失败；本邮件仅验证 SMTP 发信链路。请查看 Actions 日志。"
        result = "模型调用未通过，不能生成 AI 摘要。"
        print("LLM verification failed:", type(exc).__name__, "HTTP", getattr(exc, "status_code", "unknown"))
    html = (
        "<h1>arXiv 邮件推送：服务测试</h1>"
        "<p>这是一封修复验证邮件，不是每日论文推荐。</p>"
        "<p>" + status + "</p>"
        "<p>模型：" + escape(config.llm.generation_kwargs.model) + "</p>"
        "<p>测试回复：" + escape(result) + "</p>"
    )
    send_email(config, html, subject="[服务测试] arXiv 邮件推送修复验证")
    print("Test email sent successfully")
    if llm_error is not None:
        raise RuntimeError("SMTP test passed, but LLM verification failed") from llm_error


if __name__ == "__main__":
    main()
