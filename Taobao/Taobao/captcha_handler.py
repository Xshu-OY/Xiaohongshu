# 创建验证码处理模块
# D:\python_files\pythonProject\Taobao / Taobao / captcha_handler.py
"""验证码处理模块"""

import time
import random
import requests
from io import BytesIO
from PIL import Image


class CaptchaHandler:
    """验证码处理器"""

    def __init__(self):
        # 打码平台配置示例
        # 云码平台配置（jfbym.com）
        self.captcha_api_url = "https://api.jfbym.com/api/verify"  # 从开发文档获取
        self.api_key = "ADV-aKPh_eVr2VRMDGOo8G7oho-SPRLMrySr64"  # 你的Token
        self.user_id = "19008619691"  # 你的用户ID

        # 备用Cookie池
        self.cookie_pool = []
        self.current_cookie_index = 0

        # 账号状态
        self.account_blocked = False
        self.blocked_time = 0
        self.block_duration = 3600  # 1小时

    def is_account_blocked(self):
        """检查账号是否被封禁"""
        if self.account_blocked:
            elapsed = time.time() - self.blocked_time
            if elapsed >= self.block_duration:
                # 解封
                self.account_blocked = False
                return False
            return True
        return False

    def switch_cookie(self):
        """切换备用Cookie"""
        if self.cookie_pool:
            self.current_cookie_index = (self.current_cookie_index + 1) % len(self.cookie_pool)
            return self.cookie_pool[self.current_cookie_index]
        return None

    def add_cookie(self, cookie):
        """添加Cookie到池"""
        if cookie not in self.cookie_pool:
            self.cookie_pool.append(cookie)

    def block_account(self):
        """封禁账号"""
        self.account_blocked = True
        self.blocked_time = time.time()
        self.switch_cookie()

    def solve_simple_captcha(self, image_bytes):
        """
        处理简单图形验证码
        使用Tesseract OCR或ddddocr
        """
        try:
            # 尝试使用ddddocr
            try:
                import ddddocr
                ocr = ddddocr.DdddOcr()
                result = ocr.classification(image_bytes)
                if result:
                    return result
            except ImportError:
                pass

            # 尝试使用Tesseract
            try:
                from PIL import Image
                import pytesseract

                image = Image.open(BytesIO(image_bytes))
                # 预处理：转灰度、二值化
                image = image.convert('L')
                threshold = 127
                image = image.point(lambda x: 0 if x < threshold else 255, '1')

                result = pytesseract.image_to_string(image)
                # 清理结果（只保留数字和字母）
                result = ''.join(filter(str.isalnum, result))
                if result:
                    return result
            except ImportError:
                pass

        except Exception as e:
            print(f"Simple captcha solve error: {e}")

        # 如果本地识别失败，使用打码平台
        return self.solve_via_captcha_service(image_bytes)

    def solve_slider_captcha(self, background_image, slider_image):
        """
        处理滑块验证码
        返回滑块需要移动的距离
        """
        try:
            # 这里简化处理，实际需要图像匹配算法
            # 可以使用OpenCV进行模板匹配
            import cv2
            import numpy as np

            # 转换为OpenCV格式
            bg_img = cv2.imdecode(np.frombuffer(background_image, np.uint8), cv2.IMREAD_COLOR)
            slider_img = cv2.imdecode(np.frombuffer(slider_image, np.uint8), cv2.IMREAD_COLOR)

            # 模板匹配
            result = cv2.matchTemplate(bg_img, slider_img, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, max_loc = cv2.minMaxLoc(result)

            if max_val > 0.8:
                return max_loc[0]

        except Exception as e:
            print(f"Slider captcha solve error: {e}")

        # 如果本地处理失败，使用打码平台
        return self.solve_slider_via_service(background_image, slider_image)

    def solve_click_captcha(self, image_bytes, targets):
        """
        处理点选验证码
        targets: 需要点击的目标描述列表
        返回点击坐标列表
        """
        try:
            # 使用打码平台处理点选验证码
            return self.solve_click_via_service(image_bytes, targets)
        except Exception as e:
            print(f"Click captcha solve error: {e}")
            return []

    def solve_via_captcha_service(self, image_bytes):
        """
        使用打码平台解决验证码
        """
        try:
            files = {'image': ('captcha.png', image_bytes, 'image/png')}
            data = {'api_key': self.api_key, 'type': 'normal'}

            response = requests.post(self.captcha_api_url, files=files, data=data, timeout=30)
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    return result.get('code')
        except Exception as e:
            print(f"Captcha service error: {e}")

        return None

    def solve_slider_via_service(self, background_image, slider_image):
        """
        使用打码平台解决滑块验证码
        """
        try:
            files = {
                'background': ('bg.png', background_image, 'image/png'),
                'slider': ('slider.png', slider_image, 'image/png')
            }
            data = {'api_key': self.api_key, 'type': 'slider'}

            response = requests.post(self.captcha_api_url, files=files, data=data, timeout=30)
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    return result.get('distance')
        except Exception as e:
            print(f"Slider captcha service error: {e}")

        return None

    def solve_click_via_service(self, image_bytes, targets):
        """
        使用打码平台解决点选验证码
        """
        try:
            files = {'image': ('captcha.png', image_bytes, 'image/png')}
            data = {
                'api_key': self.api_key,
                'type': 'click',
                'targets': ','.join(targets)
            }

            response = requests.post(self.captcha_api_url, files=files, data=data, timeout=30)
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    return result.get('coordinates')
        except Exception as e:
            print(f"Click captcha service error: {e}")

        return []


# 全局验证码处理器实例
captcha_handler = CaptchaHandler()