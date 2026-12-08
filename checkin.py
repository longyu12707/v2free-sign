import requests
import os
import sys
from datetime import datetime, timezone, timedelta

BASE = "https://cdn.v2free.net"
EMAIL = os.environ.get("V2_EMAIL", "")
PASSWD = os.environ.get("V2_PASSWD", "")
SENDKEY = os.environ.get("SERVERCHAN_SENDKEY", "")

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36")

def push(title, desp):
    """推送到微信，没填 SendKey 就跳过"""
    if not SENDKEY:
        print("未配置 SERVERCHAN_SENDKEY，跳过推送")
        return
    try:
        requests.post(
            f"https://sctapi.ftqq.com/{SENDKEY}.send",
            data={"title": title, "desp": desp},
            timeout=15,
        )
        print("已推送微信")
    except Exception as e:
        print("推送失败:", e)

session = requests.Session()
session.headers.update({
    "User-Agent": UA,
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "X-Requested-With": "XMLHttpRequest",
    "Origin": BASE,
    "Referer": BASE + "/auth/login",
})

bj_time = datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d %H:%M")
login_msg = ""
checkin_msg = ""
ok = False

# 1) 登录
print("== 登录 ==")
try:
    login_resp = session.post(
        BASE + "/auth/login",
        data={"agree": "1", "email": EMAIL, "passwd": PASSWD, "code": ""},
        headers={"Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"},
        timeout=20,
    )
    print("状态码:", login_resp.status_code)
    print("返回:", login_resp.text)
    login_json = login_resp.json()
    login_msg = login_json.get("msg", "")
    if login_json.get("ret") != 1:
        push("V2free 签到失败", f"时间：{bj_time}\n\n登录失败：{login_msg}")
        sys.exit(1)
except Exception as e:
    print("登录异常:", e)
    push("V2free 签到失败", f"时间：{bj_time}\n\n登录异常：{e}")
    sys.exit(1)

# 2) 签到
print("\n== 签到 ==")
try:
    checkin_resp = session.post(
        BASE + "/user/checkin",
        headers={"Referer": BASE + "/user", "Content-Length": "0"},
        timeout=20,
    )
    print("状态码:", checkin_resp.status_code)
    print("返回:", checkin_resp.text)
    checkin_json = checkin_resp.json()
    checkin_msg = checkin_json.get("msg", "")
    ok = checkin_json.get("ret") == 1
except Exception as e:
    print("签到异常:", e)
    push("V2free 签到失败", f"时间：{bj_time}\n\n签到异常：{e}")
    sys.exit(1)

# 3) 推送结果
if ok:
    push("V2free 签到成功 ✅", f"时间：{bj_time}\n\n{checkin_msg}")
else:
    push("V2free 签到未成功", f"时间：{bj_time}\n\n返回：{checkin_msg}")
