# -*- coding: utf-8 -*-
"""人工智能平台调用API"""
import json
import requests
from urllib.parse import urljoin, urlparse


class CallAPI:

    def __init__(self, url: str, app_key: str, agent_id: str, agent_version: str):
        """
        构造函数\n
        :param url: 百炼平台地址
        :param app_key: APP_KEY
        :param agent_id: 智能体ID
        :param agent_version: 智能体版本
        """
        if not url.startswith(('http://', 'https://')):
            url = 'http://' + url
        url = urlparse(url)
        self.url = f"{url.scheme}://{url.netloc}"
        self.app_key = app_key
        self.agent_id = agent_id
        self.agent_version = agent_version
        self.session_id = None
        self.files = []

    def create_session(self) -> str:
        """
        创建会话\n
        :return: session_id
        """
        response = requests.post(
            urljoin(self.url, "/lmp-cloud-ias-server/api/session/create"),
            headers={
                "Content-type": "application/json;charset=utf-8",
                "Authorization": self.app_key
            },
            json={
                "agentId": self.agent_id,
                "agentVersion": self.agent_version
            }
        )
        response.raise_for_status()
        response.encoding = "utf-8"
        self.session_id = response.json()["data"]["sessionId"]
        return self.session_id

    def upload_file(self, file_path: str) -> str:
        """
        上传文件\n
        :param file_path: 文件路径
        :return: file_id
        """
        url = urljoin(self.url, "/lmp-cloud-ias-server/api/session/file/upload")
        headers = {
            "Authorization": self.app_key,  # 必填，app_key
            # 不手动设置 Content-Type，requests 会自动设置为 multipart/form-data; boundary=...
        }
        # 表单字段
        if self.session_id is None:
            self.create_session()
        data = {
            "agentId": self.agent_id,
            "sessionId": self.session_id,
            "agentVersion": self.agent_version
        }
        # 读取文件并构造 files 参数，字段名必须为 "File"
        with open(file_path, "rb") as f:
            files = {
                "File": (file_path.split("/")[-1], f, "application/octet-stream")
            }
            response = requests.post(url, headers=headers, data=data, files=files)
        response.raise_for_status()
        response.encoding = "utf-8"
        file_id = response.json()["data"]["fileId"]
        self.files.append(file_id)
        return file_id

    def run_session(self, prompt: str, stream: bool = False):
        """
        智能体会话\n
        :param prompt: 提示词
        :param stream: 是否流式调用
        :return:
        """
        if self.session_id is None:
            self.create_session()
        body = {
            "agentId": self.agent_id,
            "agentVersion": self.agent_version,
            "sessionId": self.session_id,
            "text": prompt,
            "stream": stream
        }
        # TODO 平台暂不支持文件解析
        if self.files:
            body["files"] = self.files
            body["fileInfos"] = []
            for file in self.files:
                body["fileInfos"].append({
                    "transferMethod": "local_file",
                    "uploadFileId": file,
                    "mimeType": "application/octet-stream"
                })
        response = requests.post(
            urljoin(self.url, "/lmp-cloud-ias-server/api/session/run/V2"),
            headers={
                "Content-type": "application/json;charset=utf-8",
                "Authorization": self.app_key
            },
            json=body,
            stream=stream
        )
        response.raise_for_status()
        response.encoding = "utf-8"
        if stream:
            return self.__run_session_stream__(response)
        else:
            return response.json()["data"]["answer"]

    @staticmethod
    def __run_session_stream__(response):
        for line in response.iter_lines(decode_unicode=True):
            if not line:
                continue
            if line.startswith("data:"):
                payload = line[len("data:"):].strip()
                if "[DONE]" == payload:
                    break
                chunk = json.loads(payload)
                if chunk["isEnd"]:
                    break
                yield chunk["answer"]

    def delete_session(self):
        """
        删除会话\n
        :return: 已有会话删除返回True，原先没有会话返回False
        """
        if self.session_id:
            response = requests.post(
                urljoin(self.url, "/lmp-cloud-ias-server/api/session/delete"),
                headers={
                    "Content-type": "application/json;charset=utf-8",
                    "Authorization": self.app_key
                },
                json={
                    "agentId": self.agent_id,
                    "agentVersion": self.agent_version,
                    "sessionId": self.session_id
                }
            )
            response.raise_for_status()
            response.encoding = "utf-8"
            return True
        else:
            return False
