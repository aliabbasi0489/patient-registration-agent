# ============================================
# PATIENT REGISTRATION SYSTEM - RESTART GUIDE
# ============================================

# TERMINAL 1 (Backend):
cd C:\Users\dell\OneDrive\Desktop\patient-registration-agent\backend
python main.py

# TERMINAL 2 (ngrok):
cd C:\Users\dell\Desktop
ngrok http 8000 --region us
Open a NEW terminal and run:
curl http://localhost:4040/api/tunnels
Youll get the public url eg public_url":"https://chef-pettiness-unsoiled.ngrok-free.dev"
The public url will be https://chef-pettiness-unsoiled.ngrok-free.dev


# Then:
# 1. Copy new ngrok URL from Terminal 2
Both Places Need the New URL:
1. Tool Settings (register_patient tool)
Go to: Tools → register_patient → Server URL

text
https://YOUR-NEW-URL.ngrok-free.dev/webhook/vapi
2. Phone Number Settings
Go to: Phone Numbers → Your Phone Number → Server URL

text
https://YOUR-NEW-URL.ngrok-free.dev/webhook/vapi
# 2. Update Vapi dashboard with: NEW-URL/webhook/vapi
# 3. Test: https://NEW-URL.ngrok-free.dev/health

# Phone number stays the same: +15513990121