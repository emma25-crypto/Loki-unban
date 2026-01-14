"""
LOKI UNBAN - Professional WhatsApp Ban Appeal Manager
Premium tool for managing WhatsApp account recovery
"""

import json
import datetime
import time
import requests
import re
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import csv
import os
import sys

class LokiUnbanManager:
    def __init__(self):
        self.appeals_file = "whatsapp_appeals.json"
        self.contacts_file = "contacts.csv"
        self.config_file = "config.json"
        self.logo = """
╦  ┌─┐┬┌─┌─┐┌─┐  ╔╗ ┌─┐┌─┐┬┌─
║  │ │├┴┐└─┐├┤   ╠╩╗├─┤│  ├┴┐
╩═╝└─┘┴ ┴└─┘└─┘  ╚═╝┴ ┴└─┘┴ ┴
        """
        self.load_config()
        
    def load_config(self):
        """Load configuration including user email"""
        default_config = {
            "user_email": "your-email@example.com",
            "backup_email": "backup-email@example.com",
            "whatsapp_support_email": "support@support.whatsapp.com",
            "appeal_cooldown_days": 7,
            "max_appeals_per_number": 3
        }
        
        try:
            with open(self.config_file, 'r') as f:
                self.config = json.load(f)
        except FileNotFoundError:
            self.config = default_config
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
    
    def display_header(self):
        """Display Loki Unban header"""
        os.system('cls' if os.name == 'nt' else 'clear')
        print("\033[96m" + "="*60 + "\033[0m")
        print("\033[95m" + self.logo + "\033[0m")
        print("\033[96m" + "="*60 + "\033[0m")
        print("\033[93m🤖 Professional WhatsApp Account Recovery Tool\033[0m")
        print("\033[90mVersion 2.0 | © 2024 Loki Unban Solutions\033[0m")
        print("\033[96m" + "="*60 + "\033[0m\n")
    
    def verify_phone_number(self, phone_number: str) -> dict:
        """Verify phone number format and validity"""
        cleaned = re.sub(r'\D', '', phone_number)
        
        if not cleaned:
            return {"valid": False, "error": "❌ Invalid phone number"}
        
        if len(cleaned) < 10 or len(cleaned) > 15:
            return {"valid": False, "error": "❌ Invalid phone number length"}
        
        formatted = f"+{cleaned}" if not cleaned.startswith('+') else cleaned
        
        return {
            "valid": True,
            "cleaned": cleaned,
            "formatted": formatted,
            "country_code": cleaned[:3] if len(cleaned) > 10 else None
        }
    
    def check_number_status(self, phone_number: str) -> dict:
        """Check WhatsApp number status"""
        verification = self.verify_phone_number(phone_number)
        if not verification["valid"]:
            return {"status": "invalid", "error": verification["error"]}
        
        try:
            whatsapp_url = f"https://wa.me/{verification['cleaned']}"
            
            response = requests.get(
                whatsapp_url,
                headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                },
                timeout=10,
                allow_redirects=True
            )
            
            if response.status_code == 200:
                if "This phone number is not available on WhatsApp" in response.text:
                    return {
                        "status": "banned",
                        "url": whatsapp_url,
                        "suggestion": "🔴 Account appears to be banned or not registered"
                    }
                elif "Continue to Chat" in response.text or "Message" in response.text:
                    return {
                        "status": "active",
                        "url": whatsapp_url,
                        "message": "🟢 Number appears to be active on WhatsApp"
                    }
                else:
                    return {
                        "status": "unknown",
                        "url": whatsapp_url,
                        "message": "🟡 Unable to determine status"
                    }
            else:
                return {
                    "status": "error",
                    "url": whatsapp_url,
                    "error": f"HTTP {response.status_code}"
                }
                
        except requests.RequestException as e:
            return {
                "status": "error",
                "error": str(e),
                "suggestion": "Check internet connection and try again"
            }
    
    def generate_appeal_email(self, phone_number: str, ban_reason: str, 
                            additional_info: str = "") -> dict:
        """Generate professional appeal email"""
        
        verification = self.verify_phone_number(phone_number)
        if not verification["valid"]:
            return {"success": False, "error": verification["error"]}
        
        appeal_id = f"LKI-{datetime.datetime.now().strftime('%Y%m%d')}-{verification['cleaned'][-6:]}"
        
        subject = f"Appeal for WhatsApp Account - {verification['formatted']} - {appeal_id}"
        
        body = f"""Dear WhatsApp Support Team,

I am writing to respectfully appeal the ban on my WhatsApp account.

🔹 Appeal ID: {appeal_id}
🔹 Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
🔹 Phone Number: {verification['formatted']}
🔹 User Email: {self.config['user_email']}
🔹 Backup Email: {self.config['backup_email']}

📋 Issue Description:
{ban_reason}

📝 Additional Information:
{additional_info if additional_info else 'No additional information provided'}

I believe this may have occurred due to:
1. Possible automated system error
2. Unintentional violation
3. Account security concern

✅ Actions I've Taken:
- Reviewed and accepted WhatsApp's Terms of Service
- Updated WhatsApp to latest version
- Removed any third-party applications
- Enabled two-step verification

🤝 My Commitment:
1. Strict compliance with WhatsApp policies
2. No use of unauthorized modifications
3. Responsible use of the platform
4. Immediate reporting of any issues

🙏 Request:
1. Review my account status
2. Provide violation details if possible
3. Consider reinstatement for first offense

Thank you for your attention to this matter.

Respectfully,
{self.config['user_email']}
Phone: {verification['formatted']}
Loki Unban Appeal ID: {appeal_id}
"""
        
        return {
            "success": True,
            "appeal_id": appeal_id,
            "subject": subject,
            "body": body,
            "to_email": self.config['whatsapp_support_email'],
            "from_email": self.config['user_email'],
            "phone_number": verification['formatted'],
            "timestamp": datetime.datetime.now().isoformat()
        }
    
    def save_appeal(self, phone_number: str, ban_reason: str, 
                   appeal_data: dict, status: str = "pending") -> None:
        """Save appeal to JSON file"""
        
        appeal_record = {
            'appeal_id': appeal_data['appeal_id'],
            'phone_number': phone_number,
            'ban_reason': ban_reason,
            'email_subject': appeal_data['subject'],
            'email_body': appeal_data['body'],
            'status': status,
            'date_submitted': datetime.datetime.now().isoformat(),
            'user_email': self.config['user_email'],
            'last_checked': None,
            'attempts': 1
        }
        
        try:
            with open(self.appeals_file, 'r') as f:
                appeals = json.load(f)
        except FileNotFoundError:
            appeals = []
        except json.JSONDecodeError:
            appeals = []
        
        appeals.append(appeal_record)
        
        with open(self.appeals_file, 'w') as f:
            json.dump(appeals, f, indent=2, ensure_ascii=False)
        
        self.save_to_csv(appeal_record)
    
    def save_to_csv(self, appeal_record: dict):
        """Save appeal to CSV file"""
        file_exists = os.path.exists(self.contacts_file)
        
        with open(self.contacts_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=[
                'appeal_id', 'phone_number', 'ban_reason', 'status',
                'date_submitted', 'user_email', 'attempts'
            ])
            
            if not file_exists:
                writer.writeheader()
            
            writer.writerow({
                'appeal_id': appeal_record['appeal_id'],
                'phone_number': appeal_record['phone_number'],
                'ban_reason': appeal_record['ban_reason'][:100],
                'status': appeal_record['status'],
                'date_submitted': appeal_record['date_submitted'],
                'user_email': appeal_record['user_email'],
                'attempts': appeal_record['attempts']
            })
    
    def display_appeal_instructions(self, appeal_data: dict):
        """Display instructions for appeal submission"""
        print("\n" + "\033[92m" + "="*60 + "\033[0m")
        print("\033[92m✨ APPEAL GENERATED SUCCESSFULLY! ✨\033[0m")
        print("\033[92m" + "="*60 + "\033[0m")
        print(f"\n\033[96m📋 Appeal ID:\033[0m \033[93m{appeal_data['appeal_id']}\033[0m")
        print(f"\033[96m📱 Phone Number:\033[0m \033[93m{appeal_data['phone_number']}\033[0m")
        print(f"\033[96m📧 Send To:\033[0m \033[93m{appeal_data['to_email']}\033[0m")
        
        print("\n\033[96m📝 SUBMISSION INSTRUCTIONS:\033[0m")
        print("\033[94m1.\033[0m Go to: \033[93mhttps://support.whatsapp.com/\033[0m")
        print("\033[94m2.\033[0m Click 'Contact Us'")
        print("\033[94m3.\033[0m Select 'Ban Appeal' or 'Account Issues'")
        print("\033[94m4.\033[0m Copy and paste the email below:")
        
        print("\n" + "\033[95m" + "-"*60 + "\033[0m")
        print("\033[95m📨 EMAIL TEMPLATE (Copy Below):\033[0m")
        print("\033[95m" + "-"*60 + "\033[0m")
        print(f"\n\033[90mTo:\033[0m {appeal_data['to_email']}")
        print(f"\033[90mSubject:\033[0m {appeal_data['subject']}")
        print(f"\n\033[90mBody:\033[0m")
        print("\033[97m" + appeal_data['body'] + "\033[0m")
        print("\033[95m" + "-"*60 + "\033[0m")
        
        print("\n\033[96m🔧 ALTERNATIVE METHODS:\033[0m")
        print("• Twitter/X: @WhatsApp")
        print("• Facebook: @WhatsApp")
        print("• In-app support (if accessible)")
    
    def check_existing_appeals(self, phone_number: str) -> list:
        """Check if appeals already exist for this number"""
        try:
            with open(self.appeals_file, 'r') as f:
                appeals = json.load(f)
            
            number_appeals = [
                appeal for appeal in appeals 
                if appeal['phone_number'] == phone_number
            ]
            
            return number_appeals
            
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def update_appeal_status(self, appeal_id: str, new_status: str):
        """Update the status of an existing appeal"""
        try:
            with open(self.appeals_file, 'r') as f:
                appeals = json.load(f)
            
            for appeal in appeals:
                if appeal['appeal_id'] == appeal_id:
                    appeal['status'] = new_status
                    appeal['last_checked'] = datetime.datetime.now().isoformat()
                    break
            
            with open(self.appeals_file, 'w') as f:
                json.dump(appeals, f, indent=2, ensure_ascii=False)
            
            return True
        except (FileNotFoundError, json.JSONDecodeError):
            return False
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Basic email validation"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

    def setup_profile(self):
        """Setup user profile"""
        self.display_header()
        print("\033[96m👤 PROFILE SETUP\033[0m")
        print("\033[94m" + "─"*40 + "\033[0m")
        
        print(f"\n\033[90mCurrent email:\033[0m \033[93m{self.config['user_email']}\033[0m")
        print(f"\033[90mBackup email:\033[0m \033[93m{self.config['backup_email']}\033[0m")
        
        change = input("\n\033[96mUpdate profile? (y/n): \033[0m").lower()
        
        if change == 'y':
            while True:
                new_email = input("\n\033[96mEnter primary email: \033[0m").strip()
                if self.validate_email(new_email):
                    self.config['user_email'] = new_email
                    break
                else:
                    print("\033[91m❌ Invalid email format. Try again.\033[0m")
            
            while True:
                backup_email = input("\033[96mEnter backup email: \033[0m").strip()
                if self.validate_email(backup_email):
                    self.config['backup_email'] = backup_email
                    break
                else:
                    print("\033[91m❌ Invalid email format. Try again.\033[0m")
            
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
            
            print("\n\033[92m✅ Profile updated successfully!\033[0m")
            time.sleep(2)
            return True
        return False

def main():
    manager = LokiUnbanManager()
    
    # Initial setup
    if manager.config['user_email'] == "your-email@example.com":
        manager.setup_profile()
    
    while True:
        manager.display_header()
        
        print("\033[96m📱 MAIN MENU\033[0m")
        print("\033[94m" + "─"*40 + "\033[0m")
        print("\033[97m1. 📋 Check Number Status")
        print("2. ✨ Generate Appeal")
        print("3. 📊 View Appeals History")
        print("4. 🔄 Update Appeal Status")
        print("5. 👤 Update Profile")
        print("6. 📁 Export Data")
        print("7. ❌ Exit\033[0m")
        print("\033[94m" + "─"*40 + "\033[0m")
        
        choice = input("\n\033[96mSelect option (1-7): \033[0m").strip()
        
        if choice == '1':
            manager.display_header()
            print("\033[96m🔍 CHECK NUMBER STATUS\033[0m")
            print("\033[94m" + "─"*40 + "\033[0m")
            phone = input("\n\033[96mEnter phone number (+1234567890): \033[0m").strip()
            
            print("\n\033[93m⏳ Checking status...\033[0m")
            status = manager.check_number_status(phone)
            
            print("\n" + "\033[95m" + "─"*40 + "\033[0m")
            print("\033[96m📊 STATUS RESULTS:\033[0m")
            print("\033[95m" + "─"*40 + "\033[0m")
            
            status_color = {
                "banned": "\033[91m",
                "active": "\033[92m",
                "unknown": "\033[93m",
                "error": "\033[91m",
                "invalid": "\033[91m"
            }
            
            color = status_color.get(status.get('status', 'unknown'), "\033[97m")
            print(f"\nStatus: {color}{status.get('status', 'unknown').upper()}\033[0m")
            
            if 'message' in status:
                print(f"Message: {status['message']}")
            if 'url' in status:
                print(f"🔗 WhatsApp Link: \033[94m{status['url']}\033[0m")
            if 'error' in status:
                print(f"Error: \033[91m{status['error']}\033[0m")
            if 'suggestion' in status:
                print(f"💡 Suggestion: {status['suggestion']}")
            
            input("\n\033[90mPress Enter to continue...\033[0m")
        
        elif choice == '2':
            manager.display_header()
            print("\033[96m✨ GENERATE APPEAL\033[0m")
            print("\033[94m" + "─"*40 + "\033[0m")
            
            phone = input("\n\033[96mEnter banned phone number: \033[0m").strip()
            
            # Verify phone number first
            verification = manager.verify_phone_number(phone)
            if not verification['valid']:
                print(f"\033[91m{verification['error']}\033[0m")
                input("\n\033[90mPress Enter to continue...\033[0m")
                continue
            
            existing = manager.check_existing_appeals(phone)
            if existing:
                print(f"\n\033[93m⚠️  Found {len(existing)} previous appeal(s):\033[0m")
                for appeal in existing[-3:]:
                    date = appeal['date_submitted'][:10]
                    status_color = {
                        "pending": "\033[93m",
                        "approved": "\033[92m",
                        "rejected": "\033[91m",
                        "submitted": "\033[96m"
                    }.get(appeal.get('status', 'pending'), "\033[97m")
                    print(f"   • {date} - {status_color}{appeal.get('status', 'pending')}\033[0m")
                
                cont = input("\n\033[96mGenerate new appeal anyway? (y/n): \033[0m").lower()
                if cont != 'y':
                    continue
            
            print("\n\033[96m📋 Select ban reason:\033[0m")
            reasons = [
                "1. Unofficial WhatsApp version",
                "2. Spam/bulk messaging",
                "3. Community guidelines",
                "4. Multiple reports",
                "5. Automated behavior",
                "6. Other reason"
            ]
            
            for reason in reasons:
                print(f"   \033[97m{reason}\033[0m")
            
            reason_choice = input("\n\033[96mSelect (1-6) or describe: \033[0m").strip()
            
            reason_map = {
                '1': 'Using unofficial WhatsApp modification',
                '2': 'Accidental spam or bulk messaging',
                '3': 'Possible guideline violation',
                '4': 'Account may have been falsely reported',
                '5': 'Automated behavior detected',
                '6': 'Unknown reason requiring investigation'
            }
            
            ban_reason = reason_map.get(reason_choice, reason_choice)
            additional_info = input("\n\033[96mAdditional details (optional): \033[0m").strip()
            
            print("\n\033[93m⏳ Generating appeal...\033[0m")
            appeal_data = manager.generate_appeal_email(phone, ban_reason, additional_info)
            
            if appeal_data['success']:
                manager.save_appeal(phone, ban_reason, appeal_data)
                manager.display_appeal_instructions(appeal_data)
            else:
                print(f"\033[91m❌ Error: {appeal_data['error']}\033[0m")
            
            input("\n\033[90mPress Enter to continue...\033[0m")
        
        elif choice == '3':
            manager.display_header()
            print("\033[96m📊 APPEALS HISTORY\033[0m")
            print("\033[94m" + "─"*40 + "\033[0m")
            
            try:
                with open(manager.appeals_file, 'r') as f:
                    appeals = json.load(f)
                
                if not appeals:
                    print("\n\033[90mNo appeals found.\033[0m")
                else:
                    print(f"\n\033[96mTotal Appeals: {len(appeals)}\033[0m\n")
                    for i, appeal in enumerate(reversed(appeals[-10:]), 1):
                        status_color = {
                            "pending": "\033[93m",
                            "approved": "\033[92m",
                            "rejected": "\033[91m",
                            "submitted": "\033[96m"
                        }.get(appeal.get('status', 'pending'), "\033[97m")
                        
                        print(f"\033[97m{i}. {appeal.get('appeal_id', 'N/A')}\033[0m")
                        print(f"   📱 {appeal.get('phone_number', 'N/A')}")
                        print(f"   📅 {appeal.get('date_submitted', 'N/A')[:10]}")
                        print(f"   📊 Status: {status_color}{appeal.get('status', 'pending').upper()}\033[0m")
                        print(f"   📧 {appeal.get('user_email', 'N/A')}")
                        print()
            
            except (FileNotFoundError, json.JSONDecodeError):
                print("\n\033[90mNo appeals history available.\033[0m")
            
            input("\n\033[90mPress Enter to continue...\033[0m")
        
        elif choice == '4':
            manager.display_header()
            print("\033[96m🔄 UPDATE APPEAL STATUS\033[0m")
            print("\033[94m" + "─"*40 + "\033[0m")
            
            try:
                with open(manager.appeals_file, 'r') as f:
                    appeals = json.load(f)
                
                if not appeals:
                    print("\n\033[90mNo appeals found.\033[0m")
                else:
                    print("\n\033[96mRecent Appeals:\033[0m")
                    for i, appeal in enumerate(reversed(appeals[-5:]), 1):
                        print(f"{i}. {appeal.get('appeal_id', 'N/A')} - {appeal.get('phone_number', 'N/A')}")
                    
                    appeal_id = input("\n\033[96mEnter Appeal ID to update: \033[0m").strip()
                    
                    print("\n\033[96mSelect new status:\033[0m")
                    print("1. Pending")
                    print("2. Submitted")
                    print("3. Approved")
                    print("4. Rejected")
                    
                    status_choice = input("\n\033[96mSelect (1-4): \033[0m").strip()
                    
                    status_map = {
                        '1': 'pending',
                        '2': 'submitted',
                        '3': 'approved',
                        '4': 'rejected'
                    }
                    
                    new_status = status_map.get(status_choice, 'pending')
                    
                    if manager.update_appeal_status(appeal_id, new_status):
                        print(f"\n\033[92m✅ Appeal {appeal_id} updated to {new_status}\033[0m")
                    else:
                        print(f"\n\033[91m❌ Could not find appeal with ID: {appeal_id}\033[0m")
            
            except (FileNotFoundError, json.JSONDecodeError):
                print("\n\033[90mNo appeals found.\033[0m")
            
            input("\n\033[90mPress Enter to continue...\033[0m")
        
        elif choice == '5':
            manager.setup_profile()
        
        elif choice == '6':
            manager.display_header()
            print("\033[96m📁 EXPORT DATA\033[0m")
            print("\033[94m" + "─"*40 + "\033[0m")
            
            try:
                with open(manager.appeals_file, 'r') as f:
                    appeals = json.load(f)
                
                if appeals:
                    export_file = f"loki_unban_export_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
                    
                    with open(export_file, 'w', newline='', encoding='utf-8') as f:
                        writer = csv.DictWriter(f, fieldnames=[
                            'appeal_id', 'phone_number', 'ban_reason', 'status',
                            'date_submitted', 'user_email', 'attempts'
                        ])
                        writer.writeheader()
                        for appeal in appeals:
                            writer.writerow({
                                'appeal_id': appeal.get('appeal_id', ''),
                                'phone_number': appeal.get('phone_number', ''),
                                'ban_reason': appeal.get('ban_reason', '')[:100],
                                'status': appeal.get('status', ''),
                                'date_submitted': appeal.get('date_submitted', ''),
                                'user_email': appeal.get('user_email', ''),
                                'attempts': appeal.get('attempts', 1)
                            })
                    
                    print(f"\n\033[92m✅ Exported {len(appeals)} appeals to:\033[0m")
                    print(f"\033[94m{export_file}\033[0m")
                else:
                    print("\n\033[90mNo data to export.\033[0m")
            
            except (FileNotFoundError, json.JSONDecodeError):
                print("\n\033[90mNo data available for export.\033[0m")
            
            input("\n\033[90mPress Enter to continue...\033[0m")
        
        elif choice == '7':
            manager.display_header()
            print("\033[96m👋 THANK YOU FOR USING LOKI UNBAN!\033[0m")
            print("\033[94m" + "─"*40 + "\033[0m")
            print("\n\033[97mRemember to always follow WhatsApp's Terms of Service.\033[0m")
            print("\033[90mFor support: contact@lokiunban.com\033[0m\n")
            time.sleep(2)
            break
        
        else:
            print("\n\033[91m❌ Invalid option. Please try again.\033[0m")
            time.sleep(1)

if __name__ == "__main__":
    # Initialize required files
    files = ["whatsapp_appeals.json", "contacts.csv", "config.json"]
    for filename in files:
        if not os.path.exists(filename):
            if filename == "config.json":
                with open(filename, 'w') as f:
                    json.dump({
                        "user_email": "your-email@example.com",
                        "backup_email": "backup-email@example.com",
                        "whatsapp_support_email": "support@support.whatsapp.com",
                        "appeal_cooldown_days": 7,
                        "max_appeals_per_number": 3
                    }, f, indent=2)
            elif filename.endswith('.json'):
                with open(filename, 'w') as f:
                    json.dump([], f)
            else:
                open(filename, 'w').close()
    
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n\033[93m👋 Program terminated by user. Goodbye!\033[0m")
        sys.exit(0)
    except Exception as e:
        print(f"\n\033[91m❌ An error occurred: {e}\033[0m")
        print("\033[90mPlease restart the application.\033[0m")
        sys.exit(1)