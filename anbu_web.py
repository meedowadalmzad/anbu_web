import requests
import sys

def banner():
    print("""
\033[1;36m
  █████╗ ███╗   ██╗██████╗ ██╗   ██╗
 ██╔══██╗████╗  ██║██╔══██╗██║   ██║
 ███████║██╔██╗ ██║██████╔╝██║   ██║
 ██╔══██║██║╚██╗██║██╔══██╗██║   ██║
 ██║  ██║██║ ╚████║██████╔╝╚██████╔╝
 ╚═╝  ╚═╝╚═╝  ╚═══╝╚═════╝  ╚═════╝ 
     [ ANBU WEB - أداة الفحص الشامل ]
\033[0m
    """)

def main():
    banner()
    
    # طلب إدخال رابط الموقع المستهدف
    url = input("\033[1;33m[+] أدخل رابط الموقع للفحص (مثال: http://example.com): \033[0m").strip()
    
    if not url.startswith("http"):
        url = "http://" + url

    print("\n\033[1;34m[*] جاري بدء الفحص الشامل للموقع...\033[0m\n")
    
    results = []
    results.append(f"--- تقرير الفحص الأمني الشامل للموقع: {url} ---\n\n")

    # 1. فحص معلومات الخادم ورؤوس الأمان والكوكيز
    try:
        response = requests.get(url, timeout=5)
        server = response.headers.get('Server', 'غير معروف')
        powered_by = response.headers.get('X-Powered-By', 'غير معروف')
        
        print(f"\033[1;32m[ معلومات الخادم التقنية ]\033[0m")
        print(f"  - نوع الخادم (Server): {server}")
        print(f"  - التقنية المستخدمة (X-Powered-By): {powered_by}")
        results.append(f"معلومات الخادم:\n- Server: {server}\n- X-Powered-By: {powered_by}\n\n")

        # رؤوس الأمان
        print(f"\n\033[1;32m[ فحص رؤوس الأمان (Security Headers) ]\033[0m")
        results.append("رؤوس الأمان (Security Headers):\n")
        headers_to_check = ['X-Frame-Options', 'X-XSS-Protection', 'Content-Security-Policy', 'Strict-Transport-Security']
        
        for h in headers_to_check:
            if h in response.headers:
                print(f"  [✔] {h}: موجود")
                results.append(f"- {h}: موجود\n")
            else:
                print(f"  [✖] {h}: غير موجود (ثغرة محتملة)")
                results.append(f"- {h}: غير موجود (ثغرة محتملة)\n")

        # أمان الكوكيز (Cookies)
        print(f"\n\033[1;32m[ فحص ملفات تعريف الارتباط (Cookies) ]\033[0m")
        results.append("\nأمان ملفات تعريف الارتباط (Cookies):\n")
        cookies = response.cookies
        if cookies:
            for cookie in cookies:
                print(f"  - اسم الكوكيز: {cookie.name} | Secure: {cookie.secure}")
                results.append(f"- Cookie: {cookie.name} (Secure: {cookie.secure})\n")
        else:
            print("  [-] لم يتم رصد كوكيز مرسلة في الاستجابة الرئيسية.")
            results.append("لم يتم رصد كوكيز مرسلة في الصفحة الرئيسية.\n")

    except requests.exceptions.RequestException as e:
        print(f"\033[1;31m[!] تعذر الاتصال بالرابط الأساسي: {e}\033[0m")
        results.append(f"خطأ في الاتصال الأساسي: {e}\n")

    # 2. فحص ملف robots.txt
    print(f"\n\033[1;32m[ فحص ملف robots.txt ]\033[0m")
    results.append("\nفحص ملف robots.txt:\n")
    try:
        robots_url = f"{url.rstrip('/')}/robots.txt"
        res_robots = requests.get(robots_url, timeout=4)
        if res_robots.status_code == 200:
            print(f"  [✔] ملف robots.txt مكشوف ومتاح!")
            results.append(f"ملف robots.txt مكشوف:\n{res_robots.text[:400]}\n")
        else:
            print(f"  [✖] ملف robots.txt غير متاح ({res_robots.status_code})")
            results.append("ملف robots.txt غير متاح.\n")
    except:
        print(f"  [!] خطأ أثناء محاولة فحص robots.txt")

    # 3. فحص المسارات والمجلدات الحساسة
    print(f"\n\033[1;32m[ فحص المسارات والمجلدات الحساسة ]\033[0m\n")
    results.append("\nالمسارات والمجلدات الحساسة:\n")
    
    paths = [
        "admin/",
        "uploads/",
        "config.php",
        ".git/",
        "login.php",
        "dashboard/",
        "backup.zip",
        "wp-login.php",
        "xmlrpc.php",
        "phpinfo.php"
    ]

    for path in paths:
        full_url = f"{url.rstrip('/')}/{path}"
        try:
            res = requests.get(full_url, timeout=3)
            if res.status_code == 200:
                print(f"  \033[1;31m[!] مسار مكشوف (200): /{path}\033[0m")
                results.append(f"مسار مكشوف (200): /{path}\n")
            elif res.status_code == 403:
                print(f"  \033[1;33m[-] مسار محظور (403): /{path}\033[0m")
                results.append(f"مسار محظور (403): /{path}\n")
        except:
            pass

    # حفظ النتائج في ملف نانو باسم anbu_web
    with open("anbu_web", "w", encoding="utf-8") as f:
        f.writelines(results)

    print("\n\033[1;32m[✓] تم الانتهاء من الفحص الشامل وحفظ التقرير بالكامل في ملف باسم (anbu_web)\033[0m")

if __name__ == "__main__":
    main()