import time
import random
import sys
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
import urllib.parse

def send_bulk(numbers, message):
    """
    WhatsApp Web ব্যবহার করে বাল্ক মেসেজ পাঠানো - ফাইনাল ভার্সন
    
    Args:
        numbers: ফোন নম্বরের লিস্ট (স্ট্রিং)
        message: পাঠানোর মেসেজ (স্ট্রিং)
    """
    
    # Chrome ড্রাইভার সেটআপ
    try:
        service = Service(ChromeDriverManager().install())
        options = webdriver.ChromeOptions()
        
        # অপশনস
        options.add_argument("--start-maximized")
        options.add_argument("--disable-notifications")
        options.add_argument("--disable-infobars")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # User Agent সেট করা
        options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        driver = webdriver.Chrome(service=service, options=options)
        
        # WebDriver detection এড়াতে
        driver.execute_cdp_cmd('Page.addScriptToEvaluateOnNewDocument', {
            'source': '''
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });
                window.chrome = { runtime: {} };
            '''
        })
    except Exception as e:
        print(f"❌ Chrome ড্রাইভার লোড করতে সমস্যা: {e}")
        sys.exit(1)
    
    try:
        # WhatsApp Web ওপেন
        print("🌐 WhatsApp Web লোড হচ্ছে...")
        driver.get("https://web.whatsapp.com")
        
        # QR স্ক্যানের জন্য অপেক্ষা
        print("\n" + "="*50)
        print("📱 WhatsApp Web-এ লগইন করুন:")
        print("1. ফোনে WhatsApp খুলুন")
        print("2. Menu (তিন ডট) > Linked Devices > Link a Device")
        print("3. নিচের QR কোড স্ক্যান করুন")
        print("="*50)
        print("\n⏳ 40 সেকেন্ড অপেক্ষা করুন...")
        
        # QR স্ক্যান এবং লোডিং এর জন্য অপেক্ষা
        time.sleep(40)
        
        # লগইন হয়েছে কিনা চেক
        try:
            WebDriverWait(driver, 30).until(
                EC.presence_of_element_located((By.XPATH, '//div[@data-testid="chat-list"]'))
            )
            print("✅ লগইন সফল! WhatsApp Web প্রস্তুত।")
        except:
            print("⚠️ লগইন হতে সমস্যা, চেক করছি...")
            time.sleep(10)
            
            try:
                WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true"]'))
                )
                print("✅ লগইন সফল হয়েছে!")
            except:
                print("❌ লগইন ব্যর্থ! প্রোগ্রাম বন্ধ হচ্ছে...")
                driver.quit()
                return
        
        sent_count = 0
        failed_count = 0
        
        print(f"\n📊 মোট নম্বর: {len(numbers)}")
        print(f"📝 মেসেজ লেন্থ: {len(message)} ক্যারেক্টার")
        print("-"*50)
        
        # প্রতিটি নম্বরে মেসেজ পাঠানো
        for i, number in enumerate(numbers):
            if sent_count >= 200:
                print("⚠️ দৈনিক 200 মেসেজের লিমিট reached, বন্ধ হচ্ছে...")
                break
            
            print(f"\n[{i+1}/{len(numbers)}] {number} প্রসেস করছি...")
            
            try:
                # ========================
                # পদ্ধতি ১: সরাসরি চ্যাট URL
                # ========================
                # শুধুমাত্র নম্বর দিয়ে URL ওপেন করব, মেসেজ দিব না
                chat_url = f"https://web.whatsapp.com/send?phone={number}"
                driver.get(chat_url)
                
                # পেজ লোড হওয়ার জন্য অপেক্ষা
                time.sleep(6)
                
                # ========================
                # ইনপুট বক্স খোঁজা (মাল্টি মেথড)
                # ========================
                input_box = None
                
                try:
                    # Method 1: নতুন WhatsApp ভার্সন
                    input_box = WebDriverWait(driver, 15).until(
                        EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true"][@data-tab="10"]'))
                    )
                    print("  ✓ ইনপুট বক্স পাওয়া গেছে (data-tab='10')")
                except:
                    try:
                        # Method 2: পুরোনো WhatsApp ভার্সন
                        input_box = WebDriverWait(driver, 10).until(
                            EC.presence_of_element_located((By.XPATH, '//footer//div[@contenteditable="true"]'))
                        )
                        print("  ✓ ইনপুট বক্স পাওয়া গেছে (footer)")
                    except:
                        try:
                            # Method 3: alternative selector
                            input_box = WebDriverWait(driver, 10).until(
                                EC.presence_of_element_located((By.XPATH, '//div[contains(@class, "selectable-text")]'))
                            )
                            print("  ✓ ইনপুট বক্স পাওয়া গেছে (selectable-text)")
                        except Exception as e:
                            print(f"❌ ইনপুট বক্স খুঁজে পাওয়া যায়নি: {e}")
                            failed_count += 1
                            continue
                
                # ========================
                # মেসেজ টাইপ করা (স্মার্ট মেথড)
                # ========================
                if input_box:
                    try:
                        # ১. প্রথমে ইনপুট বক্সে ক্লিক করুন
                        input_box.click()
                        time.sleep(1)
                        
                        # ২. আগের কোনো টেক্সট থাকলে ক্লিয়ার করুন
                        input_box.clear()
                        time.sleep(1)
                        
                        # ৩. মেসেজ টাইপ করার আগে নতুন টেক্সট এরিয়া তৈরি করুন
                        # এটি ডুপ্লিকেশন সমস্যা সমাধান করবে
                        driver.execute_script("""
                            arguments[0].innerHTML = '';
                            arguments[0].focus();
                        """, input_box)
                        time.sleep(1)
                        
                        # ৪. মেসেজ টাইপ করুন (লাইন বাই লাইন)
                        lines = message.split('\n')
                        total_lines = len(lines)
                        
                        print(f"  📝 মেসেজ টাইপ করা হচ্ছে ({total_lines} লাইন)...")
                        
                        for line_index, line in enumerate(lines):
                            # প্রতিটি লাইন টাইপ করুন
                            if line.strip():  # শুধু খালি লাইন স্কিপ করুন
                                input_box.send_keys(line)
                            
                            # শেষ লাইন ছাড়া Shift+Enter প্রেস করুন
                            if line_index < total_lines - 1:
                                # Shift+Enter = নতুন লাইন (সেন্ড না করে)
                                input_box.send_keys(Keys.SHIFT + Keys.ENTER)
                                time.sleep(0.1)  # ছোট ডিলে
                        
                        print(f"  ✓ মেসেজ টাইপ সম্পূর্ণ")
                        time.sleep(2)  # টাইপিং শেষ হওয়ার জন্য অপেক্ষা
                        
                    except Exception as e:
                        print(f"❌ মেসেজ টাইপ করতে সমস্যা: {str(e)[:100]}")
                        
                        # বিকল্প পদ্ধতি: JavaScript দিয়ে সরাসরি টেক্সট সেট করুন
                        try:
                            print("  ↪️ JavaScript দিয়ে মেসেজ সেট করার চেষ্টা করছি...")
                            driver.execute_script("""
                                arguments[0].innerText = arguments[1];
                                arguments[0].dispatchEvent(new Event('input', { bubbles: true }));
                            """, input_box, message)
                            time.sleep(2)
                            print("  ✓ JavaScript দিয়ে মেসেজ সেট করা হয়েছে")
                        except Exception as js_error:
                            print(f"❌ JavaScript মেথডও ফেল করেছে: {str(js_error)[:100]}")
                            failed_count += 1
                            continue
                
                # ========================
                # সেন্ড বাটন চাপা (মাল্টি মেথড)
                # ========================
                send_success = False
                
                # Method 1: aria-label="Send" বাটন
                try:
                    send_button = WebDriverWait(driver, 10).until(
                        EC.element_to_be_clickable((By.XPATH, '//button[@aria-label="Send"]'))
                    )
                    send_button.click()
                    send_success = True
                    print(f"  ✓ Method 1: Send বাটন ক্লিক করা হয়েছে")
                except:
                    pass
                
                # Method 2: span with data-icon="send"
                if not send_success:
                    try:
                        send_button = driver.find_element(By.XPATH, '//span[@data-icon="send"]')
                        # উপরের parent button এ ক্লিক করুন
                        parent_button = send_button.find_element(By.XPATH, './ancestor::button')
                        parent_button.click()
                        send_success = True
                        print(f"  ✓ Method 2: data-icon send ক্লিক করা হয়েছে")
                    except:
                        pass
                
                # Method 3: Enter key প্রেস করা
                if not send_success:
                    try:
                        # প্রথমে ইনপুট বক্সে ফোকাস দিন
                        input_box.click()
                        time.sleep(0.5)
                        # তারপর Enter প্রেস করুন
                        input_box.send_keys(Keys.ENTER)
                        send_success = True
                        print(f"  ✓ Method 3: Enter key দিয়ে সেন্ড করা হয়েছে")
                        time.sleep(1)
                    except:
                        pass
                
                # Method 4: JavaScript দিয়ে ক্লিক করা
                if not send_success:
                    try:
                        driver.execute_script("""
                            // প্রথমে aria-label="Send" বাটন খুঁজুন
                            let sendBtn = document.querySelector('button[aria-label="Send"]');
                            
                            // যদি না পাওয়া যায়, তাহলে data-icon="send" span এর parent button খুঁজুন
                            if (!sendBtn) {
                                let sendIcon = document.querySelector('span[data-icon="send"]');
                                if (sendIcon) {
                                    sendBtn = sendIcon.closest('button');
                                }
                            }
                            
                            // যদি বাটন পাওয়া যায়, ক্লিক করুন
                            if (sendBtn) {
                                sendBtn.click();
                                return true;
                            }
                            return false;
                        """)
                        send_success = True
                        print(f"  ✓ Method 4: JavaScript দিয়ে সেন্ড করা হয়েছে")
                        time.sleep(1)
                    except:
                        pass
                
                # Method 5: Ctrl+Enter প্রেস করা
                if not send_success:
                    try:
                        input_box.click()
                        time.sleep(0.5)
                        input_box.send_keys(Keys.CONTROL + Keys.ENTER)
                        send_success = True
                        print(f"  ✓ Method 5: Ctrl+Enter দিয়ে সেন্ড করা হয়েছে")
                        time.sleep(1)
                    except:
                        pass
                
                if send_success:
                    sent_count += 1
                    print(f"✅ {number} - মেসেজ পাঠানো হয়েছে (সবমোট: {sent_count})")
                    
                    # মেসেজ সত্যিই পাঠানো হয়েছে কিনা চেক করুন
                    time.sleep(3)
                    try:
                        # পাঠানো মেসেজ দেখা যাচ্ছে কিনা চেক
                        sent_messages = driver.find_elements(By.XPATH, '//div[contains(@class, "message-out")]')
                        if sent_messages:
                            last_message = sent_messages[-1]
                            # শেষ পাঠানো মেসেজে টিক চিহ্ন আছে কিনা চেক
                            ticks = last_message.find_elements(By.XPATH, './/span[@data-icon="msg-dblcheck"]')
                            if ticks:
                                print(f"  ✓ মেসেজ ডেলিভারড (ডবল টিক)")
                            else:
                                print(f"  ✓ মেসেজ সেন্ট (সিঙ্গেল টিক)")
                    except:
                        pass
                else:
                    print(f"❌ {number} - সেন্ড বাটন খুঁজে পাওয়া যায়নি")
                    failed_count += 1
                
                # ========================
                # পরবর্তী মেসেজের জন্য অপেক্ষা
                # ========================
                if i < len(numbers) - 1:  # শেষ নম্বর ছাড়া
                    delay = random.randint(30, 60)  # 30-60 সেকেন্ড
                    
                    # প্রতি 5 মেসেজে প্রোগ্রেস আপডেট
                    if sent_count % 5 == 0:
                        print(f"📊 প্রোগ্রেস: {sent_count}/{len(numbers)} সফল, {failed_count} ব্যর্থ")
                    
                    # প্রতি 10 মেসেজের পর লম্বা ব্রেক
                    if sent_count % 10 == 0 and sent_count > 0:
                        long_break = random.randint(120, 180)  # 2-3 minutes
                        print(f"🛑 {sent_count} মেসেজ সম্পূর্ণ! {long_break//60} মিনিট ব্রেক...")
                        time.sleep(long_break)
                    else:
                        print(f"⏳ পরবর্তী মেসেজের আগে {delay} সেকেন্ড অপেক্ষা...")
                        time.sleep(delay)
                        
            except TimeoutException:
                print(f"❌ {number} - টাইম আউট! স্কিপ...")
                failed_count += 1
                
                # WhatsApp রিলোড করে আবার চেষ্টা
                try:
                    driver.get("https://web.whatsapp.com")
                    time.sleep(5)
                except:
                    pass
                    
                continue
            except Exception as e:
                print(f"❌ {number} - ত্রুটি: {str(e)[:100]}")
                failed_count += 1
                continue
        
        # ========================
        # ফাইনাল রিপোর্ট
        # ========================
        print("\n" + "="*50)
        print("🎉 WhatsApp বট কাজ সম্পূর্ণ!")
        print("="*50)
        print(f"📊 মোট নম্বর: {len(numbers)}")
        print(f"📤 সফলভাবে পাঠানো: {sent_count}")
        print(f"📥 ব্যর্থ: {failed_count}")
        if numbers:
            success_rate = (sent_count/len(numbers))*100
            print(f"📈 সফলতার হার: {success_rate:.1f}%")
        print("="*50)
        
    except Exception as e:
        print(f"\n❌ গুরুতর ত্রুটি: {str(e)}")
        import traceback
        print(f"Detailed traceback:\n{traceback.format_exc()}")
    finally:
        # ব্রাউজার বন্ধ
        try:
            driver.quit()
            print("\n👋 ব্রাউজার বন্ধ করা হয়েছে")
        except:
            pass

# টেস্ট ফাংশন - লং মেসেজ সহ
def test_long_message():
    """লং মেসেজ টেস্ট করা"""
    print("🧪 WhatsApp বট লং মেসেজ টেস্ট...")
    
    # টেস্ট নম্বর - তোমার নিজের নম্বর
    test_number = "8801569107472"
    
    # তোমার আসল মেসেজ
    test_message = """🚀 আপনার স্কুলকে ১০ গুণ স্মার্ট করুন — EduService School Management Software

📌 Attendance, Result, Fees, Accounts, SMS/WhatsApp Notification, Report Card, ID Card, Payroll, Library, Admission — সবকিছু এখন একটি সিস্টেমেই!
✔ ভুল কমে
✔ সময় বাঁচে
✔ Parents, Teacher & Admin — সবাই কানেক্টেড থাকে

🌐 লাইভ ডেমো দেখুন নিজেই:
🔗 Demo Website: https://demo.example.com
👤 Login:
Username: demo_admin
Password: 123456

📊 Reporting & Dashboard কেমন কাজ করে?
📂 Drive Link: https://drive.example.com — এখানে দেখতে পারবেন:
🔹 Student Report
🔹 Attendance Sheet
🔹 Fee Collection Report
🔹 Performance Analytics

💡 আপনার স্কুলের জন্য ফ্রি সেটআপ + ট্রেনিং + ২৪/৭ সাপোর্ট
📞 Contact: +88 01830225234
📧 Pepoltek | Smart School Solution

🔥 আজই ডেমো দেখে জানান, আমরা কিভাবে আপনার স্কুলকে ডিজিটাল করবো!

— ধন্যবাদ
Zihad Milon
Senior Software Engineer | Founder, Pepoltek"""
    
    # একক নম্বরের লিস্ট তৈরি
    numbers = [test_number]
    
    # ফাংশন কল
    send_bulk(numbers, test_message)

# টেস্টের জন্য (সরাসরি রান করালে)
if __name__ == "__main__":
    test_long_message()