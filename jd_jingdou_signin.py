#!/usr/bin/env python3
"""京东京豆自动签到脚本。

使用方式：
1. 设置环境变量：export JD_COOKIE='pt_key=xxx;pt_pin=xxx;'
2. 运行：python3 jd_jingdou_signin.py

说明：
- 仅用于个人学习与自动化练习，请遵守京东平台规则。
"""

from __future__ import annotations

import json
import os
import random
import time
from datetime import datetime

import requests

SIGN_URL = "https://api.m.jd.com/client.action"


def build_user_agent() -> str:
    android_ver = random.choice(["12", "13", "14"])
    app_ver = random.choice(["12.6.0", "12.7.2", "12.8.0"])
    return (
        "okhttp/3.12.1;"
        f"jdapp;android;{app_ver};"
        f"{android_ver};network/wifi;"
        "Mozilla/5.0 (Linux; Android 13; Pixel 6)"
    )


def sign_bean(cookie: str) -> dict:
    ua = build_user_agent()
    body = {
        "fp": "-1",
        "shshshfp": "-1",
        "shshshfpa": "-1",
        "referUrl": "https://wqs.jd.com/my/jingdou/my.shtml",
        "userAgent": ua,
        "jda": "-1",
        "rn": str(int(time.time() * 1000)),
    }

    data = {
        "functionId": "signBeanAct",
        "appid": "ld",
        "client": "android",
        "clientVersion": "12.8.0",
        "body": json.dumps(body, separators=(",", ":")),
    }

    headers = {
        "User-Agent": ua,
        "Accept": "application/json,text/plain,*/*",
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "Origin": "https://wqs.jd.com",
        "Referer": "https://wqs.jd.com/",
        "Cookie": cookie,
    }

    resp = requests.post(SIGN_URL, headers=headers, data=data, timeout=15)
    resp.raise_for_status()

    try:
        return resp.json()
    except requests.exceptions.JSONDecodeError as exc:
        raise RuntimeError(f"返回内容不是有效 JSON：{resp.text[:200]}") from exc


def format_result(result: dict) -> str:
    # 常见返回结构：{"code":"0","data":{"status":"1","dailyAward":{"beanAward":{"beanCount":"3"}}}}
    code = str(result.get("code", ""))
    if code != "0":
        return f"签到失败，code={code}，返回：{result}"

    data = result.get("data") or {}
    status = str(data.get("status", ""))
    tip = data.get("dailyAward") or data.get("continuityAward") or {}

    bean_count = None
    if isinstance(tip, dict):
        bean_award = tip.get("beanAward") or {}
        if isinstance(bean_award, dict):
            bean_count = bean_award.get("beanCount")

    if status in {"1", "success", "0"}:
        if bean_count is not None:
            return f"签到成功，获得 {bean_count} 京豆。"
        return "签到成功。"

    if status in {"2", "3"}:
        return "今日可能已签到，未重复领取。"

    return f"签到结果：{result}"


def main() -> None:
    cookie = os.getenv("JD_COOKIE", "").strip()
    if not cookie:
        raise SystemExit("未检测到 JD_COOKIE 环境变量，请先设置后再运行。")

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{now}] 开始执行京豆签到...")

    try:
        result = sign_bean(cookie)
    except requests.RequestException as exc:
        raise SystemExit(f"请求失败：{exc}") from exc
    except Exception as exc:
        raise SystemExit(f"执行失败：{exc}") from exc

    print(format_result(result))


if __name__ == "__main__":
    main()
