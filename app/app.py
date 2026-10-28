import smtplib
import ssl
import json
import html
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask import Flask, render_template, request, jsonify
import socket
import time
import urllib.error
import urllib.request

app = Flask(__name__)

SENDGRID_HOST = "smtp.sendgrid.net"
SENDGRID_API_URL = "https://api.sendgrid.com/v3"


def smtp_login(server, username, password):
    """Authenticate using AUTH PLAIN only.

    smtplib's login() retries with AUTH LOGIN after a failure, but SendGrid
    closes the connection after the first 535, so the retry raises
    SMTPServerDisconnected and hides the real authentication error.
    """
    server.user, server.password = username, password
    server.auth("PLAIN", server.auth_plain)


def smtp_error_text(e):
    """Readable '<code> <message>' from an SMTPResponseException."""
    detail = e.smtp_error.decode(errors="replace") if isinstance(e.smtp_error, bytes) else e.smtp_error
    return f"{e.smtp_code} {detail}"


def render_html_email(body, footer):
    """HTML version of the test email, with the user's text escaped."""
    safe_body = html.escape(body).replace("\n", "<br>")
    return f"""
        <html><body style="font-family:Arial,sans-serif;padding:20px;background:#f5f5f5;">
        <div style="background:white;padding:30px;border-radius:10px;max-width:600px;margin:auto;border-left:4px solid #00b4d8;">
            <h2 style="color:#0096c7;">📧 SendGrid Test Email</h2>
            <p style="color:#333;">{safe_body}</p>
            <hr style="border:none;border-top:1px solid #eee;"/>
            <small style="color:#999;">{footer}</small>
        </div></body></html>
        """

def test_smtp_connection(host, port, username, password, use_ssl, use_tls, timeout=15):
    """Test SMTP connection without sending email."""
    result = {
        "success": False,
        "steps": [],
        "error": None,
        "latency_ms": None
    }

    start = time.time()
    try:
        result["steps"].append(f"🔌 Connecting to {host}:{port}...")
        if use_ssl:
            context = ssl.create_default_context()
            server = smtplib.SMTP_SSL(host, port, context=context, timeout=timeout)
        else:
            server = smtplib.SMTP(host, port, timeout=timeout)

        result["steps"].append("✅ TCP connection established")

        banner = server.ehlo()
        result["steps"].append(f"✅ Server EHLO response: {banner[1].decode() if isinstance(banner[1], bytes) else banner[1]}")

        if use_tls and not use_ssl:
            result["steps"].append("🔐 Starting TLS upgrade (STARTTLS)...")
            context = ssl.create_default_context()
            server.starttls(context=context)
            server.ehlo()
            result["steps"].append("✅ TLS connection established")

        result["steps"].append(f"🔑 Authenticating as '{username}'...")
        smtp_login(server, username, password)
        result["steps"].append("✅ Authentication successful!")
        server.quit()

        elapsed = round((time.time() - start) * 1000)
        result["latency_ms"] = elapsed
        result["success"] = True
        result["steps"].append(f"⏱️ Total connection time: {elapsed}ms")

    except smtplib.SMTPAuthenticationError as e:
        result["error"] = f"Authentication failed: Invalid API Key or username. ({smtp_error_text(e)})"
        result["steps"].append(f"❌ Auth error: {smtp_error_text(e)}")
    except smtplib.SMTPConnectError as e:
        result["error"] = f"Could not connect to {host}:{port}. Port may be blocked. ({e})"
        result["steps"].append(f"❌ Connect error: {e}")
    except ConnectionRefusedError:
        result["error"] = f"Connection refused on port {port}. Your ISP/firewall is probably blocking it — try 587 or 465."
        result["steps"].append("❌ Connection refused")
    except socket.timeout:
        result["error"] = f"Connection timed out after {timeout}s. Port {port} may be blocked by your firewall/ISP."
        result["steps"].append("❌ Timeout")
    except ssl.SSLError as e:
        result["error"] = f"SSL/TLS error: {e}"
        result["steps"].append(f"❌ SSL error: {e}")
    except Exception as e:
        result["error"] = f"Unexpected error: {type(e).__name__}: {e}"
        result["steps"].append(f"❌ Error: {e}")

    return result


def send_test_email(host, port, username, password, use_ssl, use_tls,
                    from_email, to_email, subject, body, timeout=15):
    """Send a test email via SendGrid SMTP."""
    result = {
        "success": False,
        "steps": [],
        "error": None,
        "message_id": None
    }

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = from_email
        msg["To"] = to_email
        msg["X-Mailer"] = "SendGrid SMTP Tester"

        text_part = MIMEText(body, "plain")
        html_part = MIMEText(render_html_email(body, f"Sent via SendGrid SMTP Tester | Port: {port}"), "html")

        msg.attach(text_part)
        msg.attach(html_part)

        result["steps"].append(f"📝 Email composed — From: {from_email} | To: {to_email}")
        result["steps"].append(f"🔌 Connecting to {host}:{port}...")

        if use_ssl:
            context = ssl.create_default_context()
            server = smtplib.SMTP_SSL(host, port, context=context, timeout=timeout)
        else:
            server = smtplib.SMTP(host, port, timeout=timeout)

        result["steps"].append("✅ Connected")
        server.ehlo()

        if use_tls and not use_ssl:
            result["steps"].append("🔐 Upgrading to TLS...")
            context = ssl.create_default_context()
            server.starttls(context=context)
            server.ehlo()
            result["steps"].append("✅ TLS active")

        result["steps"].append(f"🔑 Logging in as '{username}'...")
        smtp_login(server, username, password)
        result["steps"].append("✅ Authenticated!")

        result["steps"].append("📤 Sending email...")
        refused = server.sendmail(from_email, [to_email], msg.as_string())
        server.quit()

        if refused:
            result["error"] = f"Some recipients were refused: {refused}"
        else:
            result["success"] = True
            result["steps"].append(f"✅ Email sent successfully to {to_email}!")

    except smtplib.SMTPAuthenticationError as e:
        result["error"] = f"Authentication failed — Check your API Key. Detail: {smtp_error_text(e)}"
        result["steps"].append(f"❌ Auth error: {smtp_error_text(e)}")
    except smtplib.SMTPRecipientsRefused as e:
        result["error"] = f"Recipient refused: {e}"
        result["steps"].append(f"❌ Recipient refused: {e}")
    except ConnectionRefusedError:
        result["error"] = f"Connection refused on port {port}. Your ISP/firewall is probably blocking it — try 587 or 465."
        result["steps"].append("❌ Connection refused")
    except socket.timeout:
        result["error"] = f"Timeout — Port {port} may be blocked."
        result["steps"].append("❌ Timeout")
    except Exception as e:
        result["error"] = f"{type(e).__name__}: {e}"
        result["steps"].append(f"❌ {e}")

    return result


def sendgrid_api_request(method, path, api_key, payload=None, timeout=15):
    """Call the SendGrid v3 Web API. Returns (status, headers, raw_body)."""
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        f"{SENDGRID_API_URL}{path}",
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ssl.create_default_context()) as resp:
            return resp.status, resp.headers, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read()


def describe_api_error(status, raw):
    """Turn a SendGrid error response ({"errors": [{"message": ...}]}) into one line."""
    try:
        messages = [e["message"] for e in json.loads(raw).get("errors", []) if e.get("message")]
    except (ValueError, AttributeError, TypeError):
        messages = []
    detail = "; ".join(messages) or raw.decode(errors="replace")[:200] or "no details"
    return f"HTTP {status} — {detail}"


def test_api_key(api_key, timeout=15):
    """Validate an API Key against the Web API without sending email."""
    result = {
        "success": False,
        "steps": [],
        "error": None,
        "latency_ms": None
    }

    start = time.time()
    try:
        result["steps"].append(f"🌐 GET {SENDGRID_API_URL}/scopes ...")
        status, _, raw = sendgrid_api_request("GET", "/scopes", api_key, timeout=timeout)
        result["latency_ms"] = round((time.time() - start) * 1000)

        if status == 403:
            # Authenticated, but this key can't list its own scopes.
            result["success"] = True
            result["steps"].append("✅ HTTPS 403 — API Key authenticated")
            result["steps"].append("⚠️ This key can't list its scopes. Send in sandbox mode to confirm 'mail.send'.")
            return result
        if status != 200:
            result["error"] = describe_api_error(status, raw)
            result["steps"].append(f"❌ HTTPS {status}")
            return result

        scopes = json.loads(raw).get("scopes", [])
        result["steps"].append(f"✅ HTTPS 200 — API Key valid ({len(scopes)} scopes)")
        if "mail.send" in scopes:
            result["success"] = True
            result["steps"].append("✅ 'mail.send' permission present")
        else:
            result["error"] = "API Key is valid but lacks the 'mail.send' permission."
            result["steps"].append("❌ Missing 'mail.send' permission")
        result["steps"].append(f"⏱️ Total request time: {result['latency_ms']}ms")

    except TimeoutError:
        result["error"] = f"Request timed out after {timeout}s."
        result["steps"].append("❌ Timeout")
    except urllib.error.URLError as e:
        result["error"] = f"Could not reach api.sendgrid.com: {e.reason}"
        result["steps"].append(f"❌ Network error: {e.reason}")
    except Exception as e:
        result["error"] = f"Unexpected error: {type(e).__name__}: {e}"
        result["steps"].append(f"❌ Error: {e}")

    return result


def send_api_email(api_key, from_email, to_email, subject, body, sandbox, timeout=15):
    """Send a test email via the SendGrid v3 Mail Send endpoint."""
    result = {
        "success": False,
        "steps": [],
        "error": None,
        "message_id": None,
        "latency_ms": None
    }

    payload = {
        "personalizations": [{"to": [{"email": to_email}]}],
        "from": {"email": from_email},
        "subject": subject,
        "content": [
            {"type": "text/plain", "value": body},
            {"type": "text/html", "value": render_html_email(body, "Sent via SendGrid SMTP Tester | Web API v3")},
        ],
    }
    if sandbox:
        payload["mail_settings"] = {"sandbox_mode": {"enable": True}}

    start = time.time()
    try:
        result["steps"].append(f"📝 Payload built — From: {from_email} | To: {to_email}")
        if sandbox:
            result["steps"].append("🧪 Sandbox mode ON — SendGrid validates but does not deliver")
        result["steps"].append(f"📤 POST {SENDGRID_API_URL}/mail/send ...")
        status, headers, raw = sendgrid_api_request("POST", "/mail/send", api_key, payload, timeout)
        result["latency_ms"] = round((time.time() - start) * 1000)

        if status not in (200, 202):
            result["error"] = describe_api_error(status, raw)
            result["steps"].append(f"❌ HTTPS {status}")
            return result

        result["success"] = True
        result["message_id"] = headers.get("X-Message-Id")
        if sandbox:
            result["steps"].append(f"✅ HTTPS {status} — Request valid, email NOT delivered (sandbox)")
        else:
            result["steps"].append(f"✅ HTTPS {status} Accepted — Email queued for delivery to {to_email}!")
        if result["message_id"]:
            result["steps"].append(f"🆔 X-Message-Id: {result['message_id']}")

    except TimeoutError:
        result["error"] = f"Request timed out after {timeout}s."
        result["steps"].append("❌ Timeout")
    except urllib.error.URLError as e:
        result["error"] = f"Could not reach api.sendgrid.com: {e.reason}"
        result["steps"].append(f"❌ Network error: {e.reason}")
    except Exception as e:
        result["error"] = f"{type(e).__name__}: {e}"
        result["steps"].append(f"❌ {e}")

    return result


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/test-connection", methods=["POST"])
def api_test_connection():
    data = request.json
    port = int(data.get("port", 587))
    use_ssl = port == 465
    use_tls = port in (587, 25)

    result = test_smtp_connection(
        host=SENDGRID_HOST,
        port=port,
        username=data.get("username", "apikey"),
        password=data.get("api_key", ""),
        use_ssl=use_ssl,
        use_tls=use_tls,
    )
    return jsonify(result)


@app.route("/api/send-email", methods=["POST"])
def api_send_email():
    data = request.json
    port = int(data.get("port", 587))
    use_ssl = port == 465
    use_tls = port in (587, 25)

    result = send_test_email(
        host=SENDGRID_HOST,
        port=port,
        username=data.get("username", "apikey"),
        password=data.get("api_key", ""),
        use_ssl=use_ssl,
        use_tls=use_tls,
        from_email=data.get("from_email", ""),
        to_email=data.get("to_email", ""),
        subject=data.get("subject", "SendGrid SMTP Test"),
        body=data.get("body", "This is a test email from the SendGrid SMTP Tester."),
    )
    return jsonify(result)


@app.route("/api/webapi/test-key", methods=["POST"])
def api_webapi_test_key():
    data = request.json
    return jsonify(test_api_key(data.get("api_key", "")))


@app.route("/api/webapi/send-email", methods=["POST"])
def api_webapi_send_email():
    data = request.json
    result = send_api_email(
        api_key=data.get("api_key", ""),
        from_email=data.get("from_email", ""),
        to_email=data.get("to_email", ""),
        subject=data.get("subject", "SendGrid Web API Test"),
        body=data.get("body", "This is a test email from the SendGrid SMTP Tester."),
        sandbox=bool(data.get("sandbox", False)),
    )
    return jsonify(result)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=False)
