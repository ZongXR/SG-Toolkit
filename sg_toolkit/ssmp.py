# -*- coding: utf-8 -*-
"""安全学习记录自动上传"""
import os
import time
from datetime import datetime
import base64
from urllib.parse import urlparse
import mimetypes
from selenium.webdriver import Chrome
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains


class DownloadSecurityDayPlan:
    def __init__(self, username: str, password: str, company: str, url: str):
        """
        下载学习计划\n
        :param username: 用户名
        :param password: 密码
        :param company: 单位
        :param url: 网址（只能包含协议和域名）
        """
        self.username = username
        self.password = password
        self.company = company
        if not url.startswith(('http://', 'https://')):
            url = 'http://' + url
        url = urlparse(url)
        self.url = f"{url.scheme}://{url.netloc}"
        options = Options()
        self.prefs = {
            "download.default_directory": os.path.abspath(os.getcwd()),
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "safebrowsing.enabled": False,
            "safebrowsing.disable_download_protection": True,
            "profile.default_content_setting_values.automatic_downloads": 1
        }
        options.add_experimental_option("prefs", self.prefs)
        options.add_argument(f"--unsafely-treat-insecure-origin-as-secure={self.url}")
        options.add_argument("--disable-features=InsecureDownloadWarnings,DownloadRestrictions")
        options.add_argument("--allow-running-insecure-content")
        options.add_argument("--safebrowsing-disable-download-protection")  # 双重保险
        # 适配 Chrome 110+，禁用下载气泡的干扰
        options.add_argument("--disable-features=DownloadBubble,DownloadBubbleV2")
        self.driver = Chrome(options=options)
        self.driver.implicitly_wait(30)
        self.driver.set_script_timeout(60 * 5)
        self.vars = {}

    def teardown_method(self):
        self.driver.quit()

    def login(self):
        # Test name: login
        # Step # | name | target | value
        # 1 | open | /isc_sso/login |
        self.driver.get(self.url)
        # 3 | mouseDown | id=department |
        element = self.driver.find_element(By.ID, "department")
        actions = ActionChains(self.driver)
        actions.move_to_element(element).click_and_hold().perform()
        element = self.driver.find_element(By.CSS_SELECTOR, ".department_title")
        actions = ActionChains(self.driver)
        actions.move_to_element(element).release().perform()
        self.driver.find_element(By.CSS_SELECTOR, "#fm1 > li:nth-child(1)").click()
        self.driver.find_element(By.CSS_SELECTOR, ".tab_item2").click()
        self.driver.find_element(By.LINK_TEXT, self.company).click()

        self.driver.find_element(By.ID, "username").send_keys(self.username)
        self.driver.find_element(By.ID, "password").send_keys(self.password)

        self.driver.find_element(By.ID, "submit_login").click()

    def refresh(self):
        return self.driver.refresh()

    def enter_activity_plan(self):
        self.driver.find_element(By.XPATH, "//div[text()='班组安全建设']").click()
        time.sleep(5)
        self.__click_theme_js__()
        time.sleep(2)

    def __click_theme_js__(self):
        # 直接在 JS 中完成：定位宿主 -> 穿透 shadowRoot -> 查找“新增”span -> 点击
        self.driver.execute_script("""
            const name = arguments[0];
            var host = document.querySelector('wujie-app');
            if (!host || !host.shadowRoot) {
                throw new Error('wujie-app host or shadowRoot not found');
            }
            var span = host.shadowRoot.querySelectorAll('tr td div span')[2];
            span.click();
        """)

    def download_file(self, filename: str = ""):
        """
        下载文件\n
        :param filename: 下载文件名
        :return: 下载文件名的绝对路径
        """
        js_script = """
            var host = document.querySelector('wujie-app');
            if (!host || !host.shadowRoot) {
                throw new Error('wujie-app host or shadowRoot not found');
            }
            var spans = host.shadowRoot.querySelectorAll('div.file-list > span');
        """
        files = os.listdir(self.prefs["download.default_directory"])
        if filename:
            self.driver.execute_script(js_script + """
                const filename = arguments[0];
                for (var i = 0; i < spans.length; i++) {
                    if (spans[i].textContent.trim() === filename) {
                        spans[i].click();
                    }
                }
            """, filename)
            time.sleep(13)
            return os.path.join(self.prefs["download.default_directory"], [x for x in os.listdir(self.prefs["download.default_directory"]) if x not in files][0])
        else:
            self.driver.execute_script(js_script + """
                const sleep = ms => new Promise(r => setTimeout(r, ms)); 
                return (async () => {
                    for (var i = 0; i < spans.length; i++) {
                        spans[i].click();
                        await sleep(13000);
                    }                    
                })();
            """)
            return [os.path.join(self.prefs["download.default_directory"], xx) for xx in [x for x in os.listdir(self.prefs["download.default_directory"]) if x not in files]]

    def run(self, filename: str = ""):
        """
        下载学习计划\n
        :param filename: 下载的文件名，如果为空则全部下载
        :return: 下载文件的绝对路径
        """
        self.login()
        self.enter_activity_plan()
        return self.download_file(filename)


class FuckSecurityDayActivity:
    def __init__(self, username: str, password: str, company: str, url: str):
        """
        上传学习记录\n
        :param username: 用户名
        :param password: 密码
        :param company: 单位
        :param url: 网址
        """
        self.username = username
        self.password = password
        self.company = company
        self.url = url
        self.driver = Chrome()
        self.driver.implicitly_wait(30)
        self.vars = {}

    def teardown_method(self):
        self.driver.quit()

    def login(self):
        # Test name: login
        # Step # | name | target | value
        # 1 | open | /isc_sso/login |
        self.driver.get(self.url)
        # 3 | mouseDown | id=department |
        element = self.driver.find_element(By.ID, "department")
        actions = ActionChains(self.driver)
        actions.move_to_element(element).click_and_hold().perform()
        element = self.driver.find_element(By.CSS_SELECTOR, ".department_title")
        actions = ActionChains(self.driver)
        actions.move_to_element(element).release().perform()
        self.driver.find_element(By.CSS_SELECTOR, "#fm1 > li:nth-child(1)").click()
        self.driver.find_element(By.CSS_SELECTOR, ".tab_item2").click()
        self.driver.find_element(By.LINK_TEXT, self.company).click()

        self.driver.find_element(By.ID, "username").send_keys(self.username)
        self.driver.find_element(By.ID, "password").send_keys(self.password)

        self.driver.find_element(By.ID, "submit_login").click()

    def refresh(self):
        return self.driver.refresh()

    def __click_button_js__(self, name):
        """
        点击按钮\n
        :param name: 按钮名称
        :return:
        """
        # 直接在 JS 中完成：定位宿主 -> 穿透 shadowRoot -> 查找“新增”span -> 点击
        self.driver.execute_script("""
            const name = arguments[0];
            var host = document.querySelector('wujie-app');
            if (!host || !host.shadowRoot) {
                throw new Error('wujie-app host or shadowRoot not found');
            }
            var spans = host.shadowRoot.querySelectorAll('button span');
            for (var i = 0; i < spans.length; i++) {
                if (spans[i].textContent.trim() === name) {
                    spans[i].click();
                    return true;
                }
            }
            throw new Error('新增 button not found inside shadowRoot');
        """, name)

    def __select_type__(self):
        # 直接在 JS 中完成：定位宿主 -> 穿透 shadowRoot -> 查找“新增”span -> 点击
        self.driver.execute_script("""
            var host = document.querySelector('wujie-app');
            if (!host || !host.shadowRoot) {
                throw new Error('wujie-app host or shadowRoot not found');
            }
            var spans = host.shadowRoot.querySelectorAll('div span');
            for (var i = 0; i < spans.length; i++) {
                if (spans[i].textContent.trim() === '请选择记录类型') {
                    spans[i].click();
                    var sp = host.shadowRoot.querySelectorAll('li span');
                    for (var i = 0; i < sp.length; i++) {
                        if (sp[i].textContent.trim() === '按时') {
                            sp[i].click();
                            return true;
                        }
                    }
                }
            }
            throw new Error('请选择记录类型 按时 button not found inside shadowRoot');
        """)

    def __fill_text__(self, placeholder, text):
        """
        填充单行文本框\n
        :param placeholder: 文本框占位符
        :param text: 填充文字
        :return:
        """
        self.driver.execute_script(f"""
            var host = document.querySelector('wujie-app');
            if (!host || !host.shadowRoot) {{
                throw new Error('wujie-app host or shadowRoot not found');
            }}
            var inputs = host.shadowRoot.querySelectorAll('input[placeholder="{placeholder}"]');
            var input = inputs[inputs.length - 1];
            if (!input) {{
                throw new Error('input[placeholder="{placeholder}"] not found');
            }}

            // 关键：用原生 setter 赋值，绕开 React 的 value tracker
            var nativeSetter = Object.getOwnPropertyDescriptor(
                window.HTMLInputElement.prototype, 'value'
            ).set;
            input.focus();
            nativeSetter.call(input, arguments[0]);
            input.value = arguments[0];

            // 派发 input 和 change 事件，让 Vue/React 感知变化
            input.dispatchEvent(new Event('input', {{ bubbles: true }}));
            input.blur();
            input.dispatchEvent(new Event('change', {{ bubbles: true }}));

            return true;
        """, text)

    def __fill_text_area__(self, text):
        """
        写入学习内容\n
        :param text: 学习内容
        :return:
        """
        self.driver.execute_script("""
            var host = document.querySelector('wujie-app');
            if (!host || !host.shadowRoot) {
                throw new Error('wujie-app host or shadowRoot not found');
            }
            var editors = host.shadowRoot.querySelectorAll('#w-e-textarea-1');
            editor = editors[editors.length - 1];
            if (!editor){
                throw new Error('editor not found');
            }
            editor.focus();
        """)
        self.driver.execute_cdp_cmd("Input.insertText", {"text": text})

    @staticmethod
    def read_files_as_base64(paths):
        """
        把本地图片读成 [{name, type, base64}, ...]\n
        :param paths: 文件路径
        :return: base64
        """
        infos = []
        for p in paths:
            if not os.path.isfile(p):
                raise FileNotFoundError(p)
            mime, _ = mimetypes.guess_type(p)
            with open(p, "rb") as f:
                infos.append({
                    "name": os.path.basename(p),
                    "type": mime or "application/octet-stream",
                    "base64": base64.b64encode(f.read()).decode("ascii"),
                })
        return infos

    def __upload_files__(self, files):
        """
        上传文件\n
        :param files: 需要上传的文件列表
        :return: 上传结果
        """
        JS_INJECT_FILES = """
            var host = document.querySelector('wujie-app');
            if (!host || !host.shadowRoot) {
                throw new Error('wujie-app host or shadowRoot not found');
            }
            var uploader = host.shadowRoot.querySelector('input[type="file"][multiple]');
            if (!uploader){
                throw new Error('file uploader not found');
            }

            const fileInfos = arguments[0];      // [{name, type, base64}, ...]
            function b64ToBytes(b64) {
                const bin = atob(b64);
                const bytes = new Uint8Array(bin.length);
                for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
                return bytes;
            }

            const dt = new DataTransfer();
            for (const info of fileInfos) {
                const bytes = b64ToBytes(info.base64);
                const file  = new File([bytes], info.name, {
                    type: info.type || 'application/octet-stream',
                    lastModified: Date.now(),
                });
                dt.items.add(file);
            }


            // --- 关键步骤 1：给 files 赋值 ---
            // 绝大多数 Chrome 版本允许直接赋值；个别版本 files 只读，需要 defineProperty 兜底
            try {
                uploader.files = dt.files;
            } catch (e) {
                Object.defineProperty(uploader, 'files', {
                    value: dt.files,
                    writable: false,
                    configurable: true,
                });
            }

            // 赋值后自检
            if (!uploader.files || uploader.files.length !== fileInfos.length) {
                return 'FAIL_ASSIGN:' + (uploader.files ? uploader.files.length : -1);
            }

            // --- 关键步骤 2：派发事件 ---
            // change 是必须的；input 有的组件也监听；composed:true 让它穿透 wujie 的 shadowRoot
            uploader.dispatchEvent(new Event('input',  { bubbles: true, composed: true }));
            uploader.dispatchEvent(new Event('change', { bubbles: true, composed: true }));

            // 返回实际注入的文件名，方便 Python 侧核对
            return JSON.stringify({
                status: 'OK',
                count: uploader.files.length,
                names: Array.from(uploader.files).map(f => f.name),
            });
        """
        infos = self.read_files_as_base64(files)
        raw = self.driver.execute_script(JS_INJECT_FILES, infos)
        if not raw:
            raise RuntimeError("execute_script 返回为空，注入失败")
        result = eval(raw) if isinstance(raw, str) else raw
        return result

    def new_activity(self, theme, host, leader, coworker, content, files):
        """
        看录入一条新的活动记录\n
        :param theme: 活动主题
        :param host: 主持人
        :param leader: 上级参加人员
        :param coworker: 班组参加人员
        :param content: 学习内容
        :param files: 上传的文件
        :return:
        """
        self.__fill_text__("请输入活动主题", theme)
        self.__fill_text__("请输入主持人", host)
        self.__fill_text__("请输入上级参加人员", leader)
        self.__fill_text__("请输入本班组参加人员", coworker)
        self.__fill_text__("请选择活动开始时间", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        self.__upload_files__(files)
        self.__select_type__()
        self.__fill_text_area__(content)
        time.sleep(5)
        self.__click_button_js__("发布")

    def enter_activity_record(self):
        self.driver.find_element(By.XPATH, "//div[text()='班组安全建设']").click()
        self.driver.find_element(By.XPATH, "//li[text()='活动记录']").click()
        time.sleep(5)
        self.__click_button_js__("新增")
        time.sleep(2)

    def run(self, theme, host, leader, coworker, content, files):
        """
        上传学习记录\n
        :param theme: 活动主题
        :param host: 主持人
        :param leader: 上级参加人员
        :param coworker: 班组参加人员
        :param content: 学习内容
        :param files: 需要上传的文件
        :return:
        """
        self.login()
        self.enter_activity_record()
        self.new_activity(theme, host, leader, coworker, content, files)
