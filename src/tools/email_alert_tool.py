"""
邮件提醒工具
当标的出现缠论买点信号时，通过邮件发送提醒
"""
import json
import smtplib
import ssl
from email.mime.text import MIMEText
from email.header import Header
from email.utils import formataddr, formatdate, make_msgid
from langchain.tools import tool
from langchain.tools import ToolRuntime
from coze_coding_utils.runtime_ctx.context import new_context
from coze_workload_identity import Client


def get_email_config():
    """获取邮件配置信息"""
    client = Client()
    email_credential = client.get_integration_credential("integration-email-imap-smtp")
    return json.loads(email_credential)


@tool
def send_buy_point_alert(stock_code: str, buy_point_data: str, recipient_emails: str, runtime: ToolRuntime = None) -> str:
    """
    发送缠论买点信号邮件提醒

    Args:
        stock_code: 股票代码
        buy_point_data: 买点数据的JSON字符串，包含类型、价格、描述等信息
        recipient_emails: 收件人邮箱列表，JSON数组格式，如 '["user@example.com"]'

    Returns:
        返回发送结果
    """
    try:
        ctx = runtime.context if runtime else new_context(method="send_buy_point_alert")

        config = get_email_config()
        buy_point_dict = json.loads(buy_point_data)
        recipients = json.loads(recipient_emails)

        if not recipients:
            return "错误：收件人邮箱列表为空"

        # 构建邮件正文
        subject = f"【缠论信号】{stock_code} 出现{buy_point_dict.get('type', '买点')}信号"

        # 构建HTML内容
        html_content = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 800px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #4CAF50; color: white; padding: 20px; text-align: center; border-radius: 5px 5px 0 0; }}
                .content {{ background-color: #f9f9f9; padding: 20px; border: 1px solid #ddd; }}
                .info-table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
                .info-table th, .info-table td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
                .info-table th {{ background-color: #4CAF50; color: white; }}
                .info-table tr:nth-child(even) {{ background-color: #f2f2f2; }}
                .buy-point-type {{ font-size: 20px; font-weight: bold; color: #e74c3c; }}
                .footer {{ background-color: #f1f1f1; padding: 15px; text-align: center; border-radius: 0 0 5px 5px; font-size: 12px; color: #666; }}
                .recommendation {{ background-color: #fff3cd; border-left: 4px solid #ffc107; padding: 15px; margin: 15px 0; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>📈 缠论交易信号提醒</h1>
                </div>
                <div class="content">
                    <h2>标的代码：{stock_code}</h2>

                    <div class="recommendation">
                        <p class="buy-point-type">⚠️ {buy_point_dict.get('type', '买点信号')}</p>
                        <p><strong>信号日期：</strong>{buy_point_dict.get('date', '未知')}</p>
                        <p><strong>信号价格：</strong>{buy_point_dict.get('price', 0):.2f}</p>
                        <p><strong>信号描述：</strong>{buy_point_dict.get('description', '')}</p>
                    </div>

                    <h3>📊 详细信息</h3>
                    <table class="info-table">
                        <tr>
                            <th>项目</th>
                            <th>内容</th>
                        </tr>
        """

        # 添加更多字段（如果有）
        for key, value in buy_point_dict.items():
            if key not in ['type', 'date', 'price', 'description']:
                html_content += f"""
                        <tr>
                            <td>{key}</td>
                            <td>{value}</td>
                        </tr>
                """

        html_content += f"""
                    </table>

                    <h3>💡 操作建议</h3>
                    <ul>
                        <li><strong>入场价位：</strong>{buy_point_dict.get('price', 0):.2f}</li>
                        <li><strong>止损价位：</strong>{buy_point_dict.get('price', 0) * 0.95:.2f} (建议-5%)</li>
                        <li><strong>推荐仓位：</strong>根据您的资金管理策略确定</li>
                    </ul>

                    <p style="color: #e74c3c; font-weight: bold;">⚠️ 风险提示：以上信号仅基于技术分析，不构成投资建议。投资有风险，入市需谨慎。</p>
                </div>
                <div class="footer">
                    <p>此邮件由缠论量化交易分析师自动发送</p>
                    <p>发送时间：{formatdate(localtime=True)}</p>
                </div>
            </div>
        </body>
        </html>
        """

        # 创建邮件对象
        msg = MIMEText(html_content, "html", "utf-8")
        msg["From"] = formataddr(("缠论量化交易分析师", config["account"]))
        msg["To"] = ", ".join(recipients)
        msg["Subject"] = Header(subject, "utf-8")
        msg["Date"] = formatdate(localtime=True)
        msg["Message-ID"] = make_msgid()

        # 发送邮件
        ctx_ssl = ssl.create_default_context()
        ctx_ssl.minimum_version = ssl.TLSVersion.TLSv1_2

        attempts = 3
        last_err = None

        for i in range(attempts):
            try:
                with smtplib.SMTP_SSL(config["smtp_server"], config["smtp_port"], context=ctx_ssl, timeout=30) as server:
                    server.ehlo()
                    server.login(config["account"], config["auth_code"])
                    server.sendmail(config["account"], recipients, msg.as_string())
                    server.quit()

                return json.dumps({
                    "status": "success",
                    "message": f"买点信号邮件成功发送给 {len(recipients)} 位收件人",
                    "stock_code": stock_code,
                    "buy_point_type": buy_point_dict.get('type'),
                    "recipient_count": len(recipients)
                }, ensure_ascii=False, indent=2)

            except (smtplib.SMTPServerDisconnected, smtplib.SMTPConnectError,
                    smtplib.SMTPDataError, smtplib.SMTPHeloError, ssl.SSLError, OSError) as e:
                last_err = e
                import time
                time.sleep(1 * (i + 1))

        if last_err:
            return json.dumps({
                "status": "error",
                "message": "发送失败",
                "detail": {
                    "type": last_err.__class__.__name__,
                    "args": [a.hex() if isinstance(a, bytes) else str(a) for a in getattr(last_err, "args", [])]
                }
            }, ensure_ascii=False, indent=2)

        return json.dumps({
            "status": "error",
            "message": "发送失败: 未知错误"
        }, ensure_ascii=False, indent=2)

    except smtplib.SMTPAuthenticationError as e:
        return json.dumps({
            "status": "error",
            "message": f"认证失败: {str(e)}"
        }, ensure_ascii=False, indent=2)

    except smtplib.SMTPRecipientsRefused as e:
        return json.dumps({
            "status": "error",
            "message": "收件人被拒绝",
            "detail": {k: str(v) for k, v in getattr(e, "recipients", {}).items()}
        }, ensure_ascii=False, indent=2)

    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": f"发送失败: {str(e)}"
        }, ensure_ascii=False, indent=2)


@tool
def send_scan_report_alert(scan_results: str, recipient_emails: str, runtime: ToolRuntime = None) -> str:
    """
    发送批量扫描报告邮件

    Args:
        scan_results: 扫描结果的JSON字符串
        recipient_emails: 收件人邮箱列表，JSON数组格式

    Returns:
        返回发送结果
    """
    try:
        ctx = runtime.context if runtime else new_context(method="send_scan_report_alert")

        config = get_email_config()
        results = json.loads(scan_results)
        recipients = json.loads(recipient_emails)

        if not recipients:
            return "错误：收件人邮箱列表为空"

        # 构建邮件正文
        subject = f"【缠论扫描报告】发现 {len(results)} 个买点信号"

        # 构建HTML内容
        html_content = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 900px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #2196F3; color: white; padding: 20px; text-align: center; border-radius: 5px 5px 0 0; }}
                .content {{ background-color: #f9f9f9; padding: 20px; border: 1px solid #ddd; }}
                .stock-table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
                .stock-table th, .stock-table td {{ border: 1px solid #ddd; padding: 10px; text-align: left; }}
                .stock-table th {{ background-color: #2196F3; color: white; }}
                .stock-table tr:nth-child(even) {{ background-color: #f2f2f2; }}
                .buy-point {{ font-weight: bold; color: #e74c3c; }}
                .footer {{ background-color: #f1f1f1; padding: 15px; text-align: center; border-radius: 0 0 5px 5px; font-size: 12px; color: #666; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🔍 缠论批量扫描报告</h1>
                </div>
                <div class="content">
                    <h2>扫描结果</h2>
                    <p><strong>扫描时间：</strong>{formatdate(localtime=True)}</p>
                    <p><strong>发现信号：</strong>{len(results)} 个</p>

                    <table class="stock-table">
                        <thead>
                            <tr>
                                <th>标的代码</th>
                                <th>买点类型</th>
                                <th>信号日期</th>
                                <th>信号价格</th>
                                <th>描述</th>
                            </tr>
                        </thead>
                        <tbody>
        """

        for item in results:
            html_content += f"""
                            <tr>
                                <td><strong>{item.get('stock_code', '')}</strong></td>
                                <td class="buy-point">{item.get('buy_point_type', '')}</td>
                                <td>{item.get('buy_point_date', '')}</td>
                                <td>{item.get('buy_point_price', 0):.2f}</td>
                                <td>{item.get('description', '')}</td>
                            </tr>
            """

        html_content += f"""
                        </tbody>
                    </table>

                    <h3>💡 操作建议</h3>
                    <ul>
                        <li>建议对买点信号进行二次确认，结合基本面和政策分析</li>
                        <li>严格执行止损纪律，单票建议止损-5%</li>
                        <li>控制仓位，避免过度集中</li>
                    </ul>

                    <p style="color: #e74c3c; font-weight: bold;">⚠️ 风险提示：以上信号仅基于技术分析，不构成投资建议。投资有风险，入市需谨慎。</p>
                </div>
                <div class="footer">
                    <p>此邮件由缠论量化交易分析师自动发送</p>
                    <p>发送时间：{formatdate(localtime=True)}</p>
                </div>
            </div>
        </body>
        </html>
        """

        # 创建邮件对象
        msg = MIMEText(html_content, "html", "utf-8")
        msg["From"] = formataddr(("缠论量化交易分析师", config["account"]))
        msg["To"] = ", ".join(recipients)
        msg["Subject"] = Header(subject, "utf-8")
        msg["Date"] = formatdate(localtime=True)
        msg["Message-ID"] = make_msgid()

        # 发送邮件
        ctx_ssl = ssl.create_default_context()
        ctx_ssl.minimum_version = ssl.TLSVersion.TLSv1_2

        with smtplib.SMTP_SSL(config["smtp_server"], config["smtp_port"], context=ctx_ssl, timeout=30) as server:
            server.ehlo()
            server.login(config["account"], config["auth_code"])
            server.sendmail(config["account"], recipients, msg.as_string())
            server.quit()

        return json.dumps({
            "status": "success",
            "message": f"扫描报告邮件成功发送给 {len(recipients)} 位收件人",
            "signal_count": len(results),
            "recipient_count": len(recipients)
        }, ensure_ascii=False, indent=2)

    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": f"发送失败: {str(e)}"
        }, ensure_ascii=False, indent=2)
