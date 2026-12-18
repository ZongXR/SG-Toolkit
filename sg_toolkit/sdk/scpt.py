# -*- coding: utf-8 -*-
"""消息推送"""
from datetime import datetime
import requests
from sg_toolkit.sdk.encrypt import DESUtil


class MessagePush:
    def __init__(self, url: str, password: str):
        """
        构造函数\n
        :param url: 服务器地址
        :param password: 密钥
        """
        self.url = url
        self.password = password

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
                "dataTime": DESUtil.encrypt(self.password, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            }
        )
        return response.json()
