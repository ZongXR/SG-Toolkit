# -*- coding: utf-8 -*-
"""消息推送"""
from datetime import datetime
from urllib.parse import urlparse
import requests
from sg_toolkit.sdk.encrypt import DESUtil


class MessagePush:
    def __init__(self, url: str, key: str):
        """
        构造函数\n
        :param url: 服务器地址
        :param key: 密钥
        """
        if not url.startswith(('http://', 'https://')):
            url = 'http://' + url
        url = urlparse(url)
        self.url = f"{url.scheme}://{url.netloc}/scpt/setMessage"
        self.key = key

    def push(self, receiver: str, content: str) -> dict:
        """
        推送消息\n
        :param receiver: 消息接收人
        :param content: 消息内容
        :return:
        """
        response = requests.get(
            url=self.url,
            params={
                "user": receiver,
                "content": content,
                "dataTime": DESUtil.encrypt(self.key, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            }
        )
        return response.json()
