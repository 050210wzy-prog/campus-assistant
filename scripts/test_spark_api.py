import sys
from pathlib import Path

from openai import OpenAI

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import settings


def main() -> None:
    if not settings.spark_api_password:
        print("未配置 SPARK_API_PASSWORD。请先复制 .env.example 为 .env，并填写星火 HTTP APIPassword。")
        return

    client = OpenAI(api_key=settings.spark_api_password, base_url=settings.spark_base_url)
    try:
        response = client.chat.completions.create(
            model=settings.spark_model,
            messages=[{"role": "user", "content": "你好，请用一句话介绍你自己。"}],
            temperature=0.2,
            user="campusmate-test",
            extra_body={"thinking": {"type": settings.spark_thinking}},
        )
        print(response.choices[0].message.content)
    except Exception as exc:
        print("星火 API 连接失败。")
        print("常见原因：Windows 防火墙/代理限制了 Python 外网访问，或当前网络禁止访问 spark-api-open.xf-yun.com。")
        print(f"错误信息：{exc}")


if __name__ == "__main__":
    main()
