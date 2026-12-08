import requests
import os
import sys

BASE = "https://cdn.v2free.net"
EMAIL = os.environ.get("V2_EMAIL", "")
PASSWD = os.environ.get("V2_PASSWD", "")

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36")

session = requests.Session()
session.headers.update({
    "User-Agent": UA,
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "X-Requested-With": "XMLHttpRequest",
    "Origin": BASE,
    "Referer": BASE + "/auth/login",
})

# 1) 登录
print("== 登录 ==")
login_resp = session.post(
    BASE + "/auth/login",
    data={
        "agree": "1",
        "email": EMAIL,
        "passwd": PASSWD,
        "code": "",
    },
    headers={"Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"},
    timeout=20,
)
print("状态码:", login_resp.status_code)
print("返回:", login_resp.text)

try:
    login_json = login_resp.json()
except Exception:
    print("登录返回不是 JSON，中止")
    sys.exit(1)

if login_json.get("ret") != 1:
    print("登录失败:", login_json.get("msg"))
    sys.exit(1)

# 2) 签到
print("\n== 签到 ==")
checkin_resp = session.post(
    BASE + "/user/checkin",
    headers={
        "Referer": BASE + "/user",
        "Content-Length": "0",
    },
    timeout=20,
)
print("状态码:", checkin_resp.status_code)
print("返回:", checkin_resp.text)
