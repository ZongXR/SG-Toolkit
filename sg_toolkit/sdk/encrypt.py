# -*- coding: utf-8 -*-
"""加密算法"""
import base64
from Crypto.Cipher import DES
from Crypto.Util.Padding import pad, unpad


class DESUtil:
    # 固定偏移量，8 字节
    IV_PARAMETER = "12345678"
    # 算法
    ALGORITHM = "DES"
    # 加密/解密算法-工作模式-填充模式
    CIPHER_ALGORITHM = "DES/CBC/PKCS5Padding"
    # 默认编码
    CHARSET = "utf-8"

    @staticmethod
    def _generate_key(password: str) -> bytes:
        """生成 8 字节 DES 密钥"""
        key_bytes = password.encode(DESUtil.CHARSET)
        # DES 密钥固定为 8 字节，取前 8 字节
        if len(key_bytes) < 8:
            raise ValueError("加密失败，key不能小于8位")
        return key_bytes[:8]

    @staticmethod
    def encrypt(password: str, data: str) -> str:
        """
        DES 加密字符串
        :param password: 加密密码，长度不能小于8
        :param data: 待加密字符串
        :return: Base64 编码的密文
        """
        if password is None or len(password) < 8:
            raise RuntimeError("加密失败，key不能小于8位")
        if data is None:
            return None
        try:
            key = DESUtil._generate_key(password)
            iv = DESUtil.IV_PARAMETER.encode(DESUtil.CHARSET)
            cipher = DES.new(key, DES.MODE_CBC, iv)
            plaintext = data.encode(DESUtil.CHARSET)
            # PKCS5Padding 实际与 PKCS7 填充相同（块大小 8）
            padded_data = pad(plaintext, DES.block_size)
            ciphertext = cipher.encrypt(padded_data)
            # 标准 Base64 编码，解码为 ASCII 字符串（与 Java new String(Base64.getEncoder().encode(bytes)) 等价）
            return base64.b64encode(ciphertext).decode('ascii')
        except Exception as e:
            print(e)
            return data

    @staticmethod
    def decrypt(password: str, data: str) -> str:
        """
        DES 解密字符串
        :param password: 解密密码，长度不能小于8
        :param data: 待解密字符串（Base64 编码的密文）
        :return: 解密后的明文字符串
        """
        if password is None or len(password) < 8:
            raise RuntimeError("加密失败，key不能小于8位")
        if data is None:
            return None
        try:
            key = DESUtil._generate_key(password)
            iv = DESUtil.IV_PARAMETER.encode(DESUtil.CHARSET)
            cipher = DES.new(key, DES.MODE_CBC, iv)
            # Java 使用 Base64.getMimeDecoder() 会忽略空白字符，Python 的 b64decode(validate=False) 有相同行为
            ciphertext = base64.b64decode(data.encode(DESUtil.CHARSET))
            padded_plaintext = cipher.decrypt(ciphertext)
            # 去除 PKCS7 填充
            plaintext = unpad(padded_plaintext, DES.block_size)
            return plaintext.decode(DESUtil.CHARSET)
        except Exception as e:
            print(e)
            return "109910"
