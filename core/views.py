from django.shortcuts import render
import pandas as pd
import tempfile
import os
from .whatsapp_bot import send_bulk
import threading

def send_view(request):
    status = ""

    if request.method == "POST":
        message = request.POST.get("message", "").strip()
        uploaded_file = request.FILES.get("csv_file")
        
        if not message:
            status = "❌ মেসেজ টেক্সট লিখুন!"
        elif not uploaded_file:
            status = "❌ ফাইল আপলোড করুন!"
        else:
            try:
                # ফাইল এক্সটেনশন চেক
                file_name = uploaded_file.name.lower()
                file_ext = os.path.splitext(file_name)[1]
                
                # অস্থায়ী ফাইল তৈরি
                with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as temp_file:
                    for chunk in uploaded_file.chunks():
                        temp_file.write(chunk)
                    temp_file_path = temp_file.name
                
                # ফাইল টাইপ অনুযায়ী পড়া
                df = None
                if file_ext == '.csv':
                    df = pd.read_csv(temp_file_path)
                elif file_ext in ['.xlsx', '.xls']:
                    df = pd.read_excel(temp_file_path)
                elif file_ext == '.txt':
                    with open(temp_file_path, 'r', encoding='utf-8') as f:
                        numbers_list = [line.strip() for line in f if line.strip()]
                    df = pd.DataFrame({'phone': numbers_list})
                else:
                    status = f"❌ সাপোর্টেড ফরম্যাট নয়: {file_ext}"
                    os.unlink(temp_file_path)
                    return render(request, "send.html", {"status": status})
                
                # ফোন নম্বর কলাম খোঁজা
                phone_col = None
                for col in df.columns:
                    col_lower = col.lower()
                    if 'phone' in col_lower or 'number' in col_lower or 'mobile' in col_lower or 'contact' in col_lower:
                        phone_col = col
                        break
                
                if phone_col is None and len(df.columns) > 0:
                    phone_col = df.columns[0]  # প্রথম কলামটি নিন
                
                if phone_col:
                    numbers = []
                    for num in df[phone_col].dropna():
                        num_str = str(num).strip()
                        # শুধু ডিজিট নেওয়া
                        digits = ''.join(filter(str.isdigit, num_str))
                        if digits:
                            # বাংলাদেশি নম্বর ফরম্যাট
                            if digits.startswith('880'):
                                formatted = digits
                            elif digits.startswith('01') and len(digits) == 10:
                                formatted = '880' + digits
                            elif len(digits) == 10:
                                formatted = '880' + digits
                            elif len(digits) == 11 and digits.startswith('0'):
                                formatted = '88' + digits
                            else:
                                formatted = digits
                            
                            if len(formatted) >= 11:
                                numbers.append(formatted)
                    
                    if numbers:
                        # ব্যাকগ্রাউন্ডে WhatsApp বট চালু
                        thread = threading.Thread(
                            target=send_bulk,
                            args=(numbers, message),
                            daemon=True
                        )
                        thread.start()
                        
                        status = f"✅ {len(numbers)}টি নম্বরে মেসেজ পাঠানো শুরু হয়েছে!<br>"
                        status += f"📁 ফাইল: {uploaded_file.name}<br>"
                        status += f"📱 বৈধ নম্বর: {len(numbers)}টি<br>"
                        status += f"📝 মেসেজ লেন্থ: {len(message)} ক্যারেক্টার"
                    else:
                        status = "❌ ফাইলে কোনো বৈধ ফোন নম্বর নেই!"
                else:
                    status = "❌ ফাইলে ফোন নম্বরের কলাম খুঁজে পাওয়া যায়নি!"
                
                # অস্থায়ী ফাইল ডিলিট
                os.unlink(temp_file_path)
                
            except Exception as e:
                status = f"❌ ত্রুটি: {str(e)}"
    
    return render(request, "send.html", {"status": status})