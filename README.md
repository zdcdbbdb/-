# 京东京豆自动签到脚本

## 使用方法

1. 安装依赖：

```bash
pip install requests
```

2. 设置京东 Cookie：

```bash
export JD_COOKIE='pt_key=xxx;pt_pin=xxx;'
```

3. 执行签到：

```bash
python3 jd_jingdou_signin.py
```

## 注意事项

- 仅供学习自动化脚本使用，请遵守京东平台相关规则。
- Cookie 过期后需要重新获取并更新环境变量。
