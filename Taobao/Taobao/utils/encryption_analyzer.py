# 创建加密参数逆向工具模块
# D:\python_files\pythonProject\Taobao / Taobao / utils / encryption_analyzer.py
"""加密参数分析工具"""

import re
import json
from collections import OrderedDict


class EncryptionAnalyzer:
    """加密参数分析器"""

    def __init__(self):
        # 常见加密函数特征
        self.encryption_patterns = {
            'md5': [r'md5\s*\(', r'Crypto\.MD5', r'createHash\(\s*["\']md5["\']'],
            'sha1': [r'sha1\s*\(', r'Crypto\.SHA1', r'createHash\(\s*["\']sha1["\']'],
            'sha256': [r'sha256\s*\(', r'Crypto\.SHA256', r'createHash\(\s*["\']sha256["\']'],
            'aes': [r'AES\.encrypt', r'Crypto\.AES', r'aesEncrypt'],
            'rsa': [r'RSA\.encrypt', r'Crypto\.RSA', r'rsaEncrypt'],
            'base64': [r'btoa\s*\(', r'Base64\.encode', r'atob\s*\('],
            'hmac': [r'hmac\.update', r'Crypto\.HMAC'],
        }

        # 常见混淆特征
        self.obfuscation_patterns = [
            r'eval\s*\(',
            r'function\s*$\)\s*\{.*?\}\s*\($',
            r'window\[["\'][\w]+["\']\s*=',
            r'$$(\d+)$$\s*\+\s*$$(\d+)$$',
        ]

    def analyze_js_file(self, js_content):
        """分析JavaScript文件中的加密逻辑"""
        findings = {
            'encryption_methods': [],
            'suspicious_functions': [],
            'encrypted_params': [],
            'obfuscation_detected': False,
            'recommendations': []
        }

        # 检测加密方法
        for method, patterns in self.encryption_patterns.items():
            for pattern in patterns:
                if re.search(pattern, js_content, re.IGNORECASE | re.MULTILINE):
                    findings['encryption_methods'].append(method)
                    break

        # 检测混淆
        for pattern in self.obfuscation_patterns:
            if re.search(pattern, js_content, re.DOTALL):
                findings['obfuscation_detected'] = True
                break

        # 查找可疑函数
        func_pattern = r'function\s+([a-zA-Z_]\w*)\s*$[^)]*$\s*\{[^}]*\}'
        functions = re.findall(func_pattern, js_content)
        suspicious_names = ['encrypt', 'sign', 'hash', 'encode', 'token', 'signature']
        for func_name in functions:
            if any(name in func_name.lower() for name in suspicious_names):
                findings['suspicious_functions'].append(func_name)

        # 查找加密参数
        param_pattern = r'(?:["\'])([a-zA-Z_]\w*)(?:["\'])\s*[:=]\s*(?:["\'])?([A-Za-z0-9+/=]{16,})(?:["\'])?'
        matches = re.findall(param_pattern, js_content)
        for name, value in matches:
            if len(value) >= 32:  # 长字符串可能是加密值
                findings['encrypted_params'].append({'name': name, 'length': len(value)})

        # 生成建议
        if findings['obfuscation_detected']:
            findings['recommendations'].append("检测到代码混淆，建议使用AST反混淆工具（如de4js）")

        if findings['encryption_methods']:
            findings['recommendations'].append(f"检测到加密方法: {', '.join(findings['encryption_methods'])}")
            findings['recommendations'].append("建议在浏览器开发者工具中设置断点调试")

        return findings

    def extract_signature_generation(self, js_content):
        """提取签名生成逻辑"""
        # 查找签名相关代码
        signature_patterns = [
            r'signature\s*[=:]\s*(.+?);',
            r'token\s*[=:]\s*(.+?);',
            r'sig\s*[=:]\s*(.+?);',
        ]

        signatures = []
        for pattern in signature_patterns:
            matches = re.findall(pattern, js_content)
            signatures.extend(matches)

        return signatures

    def trace_param_generation(self, param_name, js_content):
        """追踪参数生成过程"""
        # 查找参数赋值
        pattern = rf'{param_name}\s*[=:]\s*([^;]+);'
        match = re.search(pattern, js_content)
        if match:
            return match.group(1).strip()
        return None


def analyze_taobao_encryption(js_content):
    """分析淘宝加密参数"""
    analyzer = EncryptionAnalyzer()
    findings = analyzer.analyze_js_file(js_content)

    print("=" * 60)
    print("淘宝加密参数分析报告")
    print("=" * 60)

    print(f"\n检测到的加密方法:")
    for method in findings['encryption_methods']:
        print(f"  - {method}")

    print(f"\n可疑函数:")
    for func in findings['suspicious_functions']:
        print(f"  - {func}")

    print(f"\n可能的加密参数:")
    for param in findings['encrypted_params']:
        print(f"  - {param['name']}: {param['length']} 字符")

    print(f"\n是否检测到混淆: {'是' if findings['obfuscation_detected'] else '否'}")

    print(f"\n建议:")
    for rec in findings['recommendations']:
        print(f"  - {rec}")

    print("\n" + "=" * 60)
    print("参数逆向步骤建议:")
    print("=" * 60)
    print("""
1. 在浏览器开发者工具中打开淘宝搜索页面
2. 切换到Network面板，筛选XHR请求
3. 找到包含加密参数的请求（如search、detail等）
4. 在请求上右键选择"Copy" -> "Copy as cURL"
5. 在Sources面板中搜索加密参数名（如_sign、data等）
6. 设置断点，跟踪参数生成过程
7. 使用AST工具（如de4js、js-beautify）还原混淆代码
8. 提取加密算法，用Python重写

常用工具:
- Chrome开发者工具
- de4js (在线反混淆)
- js-beautify (代码美化)
- Frida (动态插桩)
- Charles/Fiddler (抓包)
""")

    return findings


# 示例使用
if __name__ == '__main__':
    # 示例JS代码（实际使用时从网页获取）
    sample_js = """
    function generateSign(params) {
        var str = Object.keys(params).sort().map(function(key) {
            return key + params[key];
        }).join('');
        return md5(str + 'secret_key');
    }
    var _sign = generateSign(data);
    """

    analyze_taobao_encryption(sample_js)