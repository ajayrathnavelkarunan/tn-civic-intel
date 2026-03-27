import streamlit as st
import pandas as pd
import plotly.express as px
import os
import random
import time
import re
from datetime import datetime, timedelta

# ==========================================
# 1. CONFIG & ULTRA-PREMIUM UI STYLING
# ==========================================
st.set_page_config(
    page_title="TN CivicIntel | Govt of Tamil Nadu", 
    layout="wide", 
    page_icon="🏛️",
    initial_sidebar_state="expanded"
)

# OFFICIAL IMAGES
TN_LOGO_URL = "https://upload.wikimedia.org/wikipedia/commons/8/81/TamilNadu_Logo.svg"
CITY_IMG_URL = "https://img.freepik.com/free-vector/city-skyline-concept-illustration_114360-8923.jpg?w=740"

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;800&family=Merriweather:wght@700&display=swap');
    
    /* 1. ANIMATED BACKGROUND */
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #f0fdfa 0%, #eef2ff 100%);
        background-attachment: fixed;
    }
    
    [data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 2px solid #fbbf24; 
        background-image: linear-gradient(to bottom, #ffffff, #fffbeb);
    }

    h1, h2, h3, .login-title {
        font-family: 'Merriweather', serif !important;
        color: #0f172a;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.1);
    }
    
    .slogan {
        font-family: 'Poppins', sans-serif;
        font-style: italic;
        color: #d97706; 
        font-weight: 600;
        letter-spacing: 1px;
        margin-bottom: 20px;
    }

    p, div, label, .stMarkdown {
        font-family: 'Poppins', sans-serif !important;
        color: #334155;
    }

    div.stButton > button {
        background: #0f766e; 
        color: white;
        border: none;
        border-radius: 8px;
        padding: 12px 24px;
        font-weight: 600;
        letter-spacing: 0.5px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        transition: all 0.3s ease-in-out;
        position: relative;
        overflow: hidden;
    }
    div.stButton > button:hover {
        background: #d97706; 
        color: #ffffff;
        transform: scale(1.02); 
        box-shadow: 0 0 15px rgba(217, 119, 6, 0.6); 
        cursor: pointer;
    }

    .stCard {
        background: rgba(255, 255, 255, 0.95);
        padding: 25px;
        border-radius: 16px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05);
    }

    .login-box {
        background: white;
        padding: 50px;
        border-radius: 20px;
        border-top: 8px solid #0f766e; 
        box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
        text-align: center;
    }
    .centered-img {
        display: block;
        margin-left: auto;
        margin-right: auto;
        width: 120px;
        filter: drop-shadow(0 4px 6px rgba(0,0,0,0.1));
    }
    
    .badge-solved { background-color: #d1fae5; color: #065f46; padding: 6px 14px; border-radius: 50px; border: 1px solid #34d399; font-weight: bold; }
    .badge-pending { background-color: #fef3c7; color: #92400e; padding: 6px 14px; border-radius: 50px; border: 1px solid #f59e0b; font-weight: bold; }
    .badge-high { background-color: #fee2e2; color: #991b1b; padding: 4px 10px; border-radius: 4px; font-weight: bold; font-size: 0.8em; }
    
    .otp-display {
        background-color: #e0f2fe;
        border: 1px dashed #0284c7;
        color: #0c4a6e;
        padding: 5px 10px;
        border-radius: 5px;
        font-family: monospace;
        font-weight: bold;
    }

    .chat-user { background: #0f766e; color: white !important; padding: 12px 18px; border-radius: 18px 18px 2px 18px; margin: 10px 0 10px auto; width: fit-content; box-shadow: 0 4px 6px rgba(15, 118, 110, 0.2); }
    .chat-bot { background: white; border-left: 4px solid #f59e0b; color: #334155; padding: 12px 18px; border-radius: 4px 18px 18px 18px; margin: 10px auto 10px 0; width: fit-content; box-shadow: 0 2px 4px rgba(0,0,0,0.05); }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. DATASETS & TRANSLATION
# ==========================================
if 'lang' not in st.session_state:
    st.session_state.lang = "English"

def _t(text):
    if st.session_state.lang == "Tamil":
        tamil_dict = {
            "Select Designation": "பதவியைத் தேர்ந்தெடுக்கவும்",
            "👤 Citizen": "👤 குடிமகன்",
            "👮 State Secretariat": "👮 மாநில செயலகம்",
            "🏛️ District Collector": "🏛️ மாவட்ட ஆட்சியர்",
            "👷 Taluk Officer": "👷 தாலுகா அதிகாரி",
            "🚓 Director General of Police (DGP)": "🚓 டிஜிபி (காவல்துறை)",
            "📊 CM Cell": "📊 முதலமைச்சர் தனிப்பிரிவு",
            "Username": "பயனர்பெயர்",
            "Password": "கடவுச்சொல்",
            "Login to Dashboard": "உள்நுழைக",
            "District Jurisdiction": "மாவட்ட எல்லை",
            "District": "மாவட்டம்",
            "Taluk": "தாலுகா",
            "Your Name": "உங்கள் பெயர்",
            "Mobile Number (Required for OTP)": "மொபைல் எண் (OTP தேவை)",
            "Email Address": "மின்னஞ்சல்",
            "Complaint Details": "புகார் விவரங்கள்",
            "🚀 Submit Complaint": "🚀 புகாரை சமர்ப்பிக்கவும்",
            "📝 File a Complaint": "📝 புகார் அளிக்க",
            "📂 Track Status (View OTP)": "📂 புகார் நிலை (OTP)",
            "🤖 Civic AI Assistant": "🤖 AI உதவியாளர்",
            "Lodge a Grievance": "புகாரை பதிவு செய்க",
            "Your Grievance History": "உங்கள் புகார் வரலாறு",
            "Total Complaints": "மொத்த புகார்கள்",
            "Pending Verification": "சரிபார்ப்பில் உள்ளவை",
            "Districts Active": "செயலில் உள்ள மாவட்டங்கள்",
            "🚀 Action Required": "🚀 நடவடிக்கை தேவை",
            "📋 Master Database": "📋 தரவுத்தளம்",
            "✅ Forward": "✅ அனுப்பு (Forward)",
            "Tasks Assignment": "பணி ஒதுக்கீடு",
            "🛡️ Review Proofs (Force Close)": "🛡️ ஆதாரங்களை சரிபார்க்க",
            "Assign to Taluk Officer": "தாலுகா அதிகாரிக்கு ஒதுக்கு",
            "✅ Approve & Close": "✅ ஒப்புதல் அளித்து மூடு",
            "❌ Reject (Send Back)": "❌ நிராகரி (திரும்ப அனுப்பு)",
            "🛠️ Field Work Tasks": "🛠️ களப்பணிகள்",
            "Choose Verification:": "சரிபார்ப்பை தேர்ந்தெடுக்கவும்:",
            "🔐 Verify via User OTP": "🔐 OTP மூலம் சரிபார்க்கவும்",
            "📸 Upload Proof (User Unreachable)": "📸 ஆதாரத்தை பதிவேற்றவும்",
            "Verify & Close": "சரிபார்த்து மூடு",
            "🚨 Crime Records (DGP)": "🚨 குற்றப் பதிவுகள் (DGP)",
            "Submit Proof": "ஆதாரத்தை சமர்ப்பிக்கவும்",
            "View Certificate": "சான்றிதழை காண்க",
            "Close Certificate": "சான்றிதழை மூடு",
            "Chief Minister's Dashboard": "முதலமைச்சர் கட்டுப்பாட்டு அறை",
            "Total Grievances": "மொத்த புகார்கள்",
            "Solved": "தீர்க்கப்பட்டவை",
            "Pending": "நிலுவையில் உள்ளவை",
            "High Priority": "அதிக முன்னுரிமை",
            "📈 Grievance Trends": "📈 புகார் போக்குகள்",
            "🚨 Priority": "🚨 முன்னுரிமை",
            "Department Load": "துறை வாரியாக",
            "District Performance": "மாவட்ட செயல்பாடு",
            "⚠️ Critical / SLA Breaches (Over 7 Days)": "⚠️ 7 நாட்களுக்கு மேலான புகார்கள்",
            "Download CSV Report": "CSV அறிக்கை பதிவிறக்கு",
            "Efficient. Transparent. Accountable.": "திறமையான. வெளிப்படையான. பொறுப்பான.",
            "Logged in as:": "உள்நுழைந்துள்ளவர்:",
            "🚪 Logout": "🚪 வெளியேறு",
            "Bridging the Government & The People": "அரசாங்கத்தையும் மக்களையும் இணைக்கும் பாலம்",
            "🔐 Secure Portal Login": "🔐 பாதுகாப்பான நுழைவாயில்",
            "👤 Public Grievance Portal": "👤 பொது புகார் நுழைவாயில்",
            "Your Voice, Our Action.": "உங்கள் குரல், எங்கள் செயல்.",
            "💡 Smart Routing: Describe your issue clearly. Our AI will automatically route it to the correct department.": "💡 திறன்மிகு அனுப்புதல்: உங்கள் பிரச்சனையை தெளிவாக விவரிக்கவும். எங்கள் AI சரியான துறைக்கு தானாகவே அனுப்பும்.",
            "Please fill all details.": "தயவுசெய்து அனைத்து விவரங்களையும் நிரப்பவும்.",
            "Building a Smarter Tamil Nadu": "திறன்மிகு தமிழ்நாட்டை உருவாக்குவோம்",
            "No records found.": "எந்த பதிவுகளும் காணப்படவில்லை.",
            "Ask a question:": "ஒரு கேள்வியைக் கேளுங்கள்:",
            "Send Message": "செய்தி அனுப்பு",
            "🌍 Filter by District": "🌍 மாவட்டம் வாரியாக வடிகட்டு",
            "All Districts": "அனைத்து மாவட்டங்கள்",
            "Description:": "விளக்கம்:",
            "No pending assignments.": "நிலுவையில் உள்ள பணிகள் இல்லை.",
            "Enter Citizen OTP": "குடிமகன் OTP ஐ உள்ளிடவும்",
            "Final Remarks": "இறுதி குறிப்புகள்",
            "Invalid OTP!": "தவறான OTP!",
            "Case Closed Successfully!": "புகார் வெற்றிகரமாக முடிக்கப்பட்டது!",
            "Proof link / Remarks": "ஆதார இணைப்பு / குறிப்புகள்",
            "High Priority Crime & Theft Cases Bypass Interface": "அதிக முன்னுரிமை குற்றங்கள் மற்றும் திருட்டு புகார்களுக்கான இடைமுகம்",
            "Complainant OTP Verification": "புகார்தாரர் OTP சரிபார்ப்பு",
            "Police Action Taken": "காவல்துறை எடுத்த நடவடிக்கை",
            "Invalid OTP Authentication.": "தவறான OTP சரிபார்ப்பு.",
            "No active high-priority crime cases pending.": "நிலுவையில் எந்த உயர் முன்னுரிமை குற்ற வழக்குகளும் இல்லை.",
            "Monitoring Governance. Ensuring Results.": "நிர்வாகத்தை கண்காணித்தல். முடிவுகளை உறுதி செய்தல்.",
            "No data available for visualization yet.": "காட்சிப்படுத்த தரவு எதுவும் இல்லை.",
            "📥 Export Data": "📥 தரவை ஏற்றுமதி செய்"
        }
        return tamil_dict.get(text, text)
    return text

DISTRICT_COORDS = {
    "Ariyalur": [11.1401, 79.0786], "Chengalpattu": [12.6841, 79.9836], "Chennai": [13.0827, 80.2707],
    "Coimbatore": [11.0168, 76.9558], "Cuddalore": [11.7480, 79.7714], "Dharmapuri": [12.1277, 78.1582],
    "Dindigul": [10.3673, 77.9803], "Erode": [11.3410, 77.7172], "Kallakurichi": [11.7384, 78.9639],
    "Kanchipuram": [12.8342, 79.7036], "Kanyakumari": [8.0883, 77.5385], "Karur": [10.9601, 78.0766],
    "Krishnagiri": [12.5266, 78.2137], "Madurai": [9.9252, 78.1198], "Mayiladuthurai": [11.1085, 79.6533],
    "Nagapattinam": [10.7672, 79.8444], "Namakkal": [11.2189, 78.1672], "Nilgiris": [11.4124, 76.6948],
    "Perambalur": [11.2342, 78.8820], "Pudukkottai": [10.3797, 78.8202], "Ramanathapuram": [9.3639, 78.8344],
    "Ranipet": [12.9271, 79.3330], "Salem": [11.6643, 78.1460], "Sivaganga": [9.8433, 78.4809],
    "Tenkasi": [8.9591, 77.3115], "Thanjavur": [10.7870, 79.1378], "Theni": [10.0104, 77.4768],
    "Thoothukudi": [8.7642, 78.1348], "Tiruchirappalli": [10.7905, 78.7047], "Tirunelveli": [8.7139, 77.7567],
    "Tirupathur": [12.4934, 78.5678], "Tiruppur": [11.1085, 77.3411], "Tiruvallur": [13.1446, 79.9083],
    "Tiruvannamalai": [12.2253, 79.0747], "Tiruvarur": [10.7722, 79.6362], "Vellore": [12.9165, 79.1325],
    "Viluppuram": [11.9401, 79.4861], "Virudhunagar": [9.5872, 77.9514]
}

TN_DATA = {
    "Ariyalur": ["Andimadam", "Ariyalur", "Sendurai", "Udayarpalayam"],
    "Chengalpattu": ["Chengalpattu", "Cheyyur", "Maduranthakam", "Pallavaram", "Tambaram", "Thirukalukundram", "Thiruporur", "Vandalur"],
    "Chennai": ["Alandur", "Ambattur", "Aminjikarai", "Ayanavaram", "Egmore", "Guindy", "Madhavaram", "Madhuravoyal", "Mambalam", "Mylapore", "Perambur", "Purasawalkam", "Sholinganallur", "Tiruvottiyur", "Tondiarpet", "Velachery"],
    "Coimbatore": ["Anaimalai", "Annur", "Coimbatore North", "Coimbatore South", "Kinathukadavu", "Madukkarai", "Mettupalayam", "Perur", "Pollachi", "Sulur", "Valparai"],
    "Cuddalore": ["Bhuvanagiri", "Chidambaram", "Cuddalore", "Kattumannarkoil", "Kurinjipadi", "Panruti", "Srimushnam", "Tittakudi", "Veppur", "Vriddhachalam"],
    "Dharmapuri": ["Dharmapuri", "Harur", "Karimangalam", "Nallampalli", "Palacode", "Pappireddipatti", "Pennagaram"],
    "Dindigul": ["Athoor", "Dindigul East", "Dindigul West", "Gujiliamparai", "Kodaikanal", "Natham", "Nilakottai", "Oddanchatram", "Palani", "Vedasandur"],
    "Erode": ["Anthiyur", "Bhavani", "Erode", "Gobichettipalayam", "Kodumudi", "Modakkurichi", "Nambiyur", "Perundurai", "Sathyamangalam", "Thalavadi"],
    "Kallakurichi": ["Chinnasalem", "Kallakurichi", "Kalvarayan Hills", "Sankarapuram", "Tirukkoilur", "Ulundurpet"],
    "Kanchipuram": ["Kanchipuram", "Kundrathur", "Sriperumbudur", "Uthiramerur", "Walajabad"],
    "Kanyakumari": ["Agastheeswaram", "Kalkulam", "Killiyoor", "Thiruvattar", "Thovalai", "Vilavancode"],
    "Karur": ["Aravakurichi", "Kadavur", "Karur", "Krishnarayapuram", "Kulithalai", "Manmangalam", "Pugalur"],
    "Krishnagiri": ["Anchetty", "Bargur", "Denkanikottai", "Hosur", "Krishnagiri", "Pochampalli", "Shoolagiri", "Uthangarai"],
    "Madurai": ["Kallikudi", "Madurai East", "Madurai North", "Madurai South", "Madurai West", "Melur", "Peraiyur", "Thirumangalam", "Thirupparankundram", "Usilampatti", "Vadipatti"],
    "Mayiladuthurai": ["Kuthalam", "Mayiladuthurai", "Sirkali", "Tharangambadi"],
    "Nagapattinam": ["Kilvelur", "Nagapattinam", "Thirukkuvalai", "Vedaranyam"],
    "Namakkal": ["Kolli Hills", "Kumarapalayam", "Mohanur", "Namakkal", "Paramathi Velur", "Rasipuram", "Sendamangalam", "Tiruchengode"],
    "Nilgiris": ["Coonoor", "Gudalur", "Kotagiri", "Kundah", "Panthalur", "Udhagamandalam"],
    "Perambalur": ["Alathur", "Kunnam", "Perambalur", "Veppanthattai"],
    "Pudukkottai": ["Alangudi", "Aranthangi", "Avudaiyarkoil", "Gandarvakottai", "Iluppur", "Karambakudi", "Kulathur", "Manamelkudi", "Ponnamaravathi", "Pudukkottai", "Thirumayam", "Viralimalai"],
    "Ramanathapuram": ["Kadaladi", "Kamuthi", "Kilaselvanur", "Mudukulathur", "Paramakudi", "Ramanathapuram", "Rameswaram", "Tiruvadanai"],
    "Ranipet": ["Arakkonam", "Arcot", "Kalavai", "Nemili", "Ranipet", "Sholingur", "Walajah"],
    "Salem": ["Attur", "Edappadi", "Gangavalli", "Kadayampatti", "Mettur", "Omalur", "Pethanaickenpalayam", "Salem", "Salem South", "Salem West", "Sankagiri", "Valapady", "Yercaud"],
    "Sivaganga": ["Devakottai", "Ilanyangudi", "Kalayarkoil", "Karaikudi", "Manamadurai", "Sivaganga", "Singampunari", "Tirupathur", "Tiruppuvanam"],
    "Tenkasi": ["Alangulam", "Kadayanallur", "Sankarankovil", "Shenkottai", "Sivagiri", "Tenkasi", "Thiruvengadam", "Vikasiravandi"],
    "Thanjavur": ["Budalur", "Kumbakonam", "Orathanadu", "Papanasam", "Pattukkottai", "Peravurani", "Thanjavur", "Thiruvaiyaru", "Thiruvidaimarudur"],
    "Theni": ["Andipatti", "Bodinayakanur", "Periyakulam", "Theni", "Uthamapalayam"],
    "Thoothukudi": ["Eral", "Ettayapuram", "Kayathar", "Kovilpatti", "Ottapidaram", "Sathankulam", "Srivaikuntam", "Thoothukudi", "Tiruchendur", "Vilathikulam"],
    "Tiruchirappalli": ["Lalgudi", "Manapparai", "Marungapuri", "Musiri", "Srirangam", "Thiruverumbur", "Thottiyam", "Thuraiyur", "Tiruchirappalli East", "Tiruchirappalli West"],
    "Tirunelveli": ["Ambasamudram", "Cheranmahadevi", "Manur", "Nanguneri", "Palayamkottai", "Radhapuram", "Thisayanvilai", "Tirunelveli"],
    "Tirupathur": ["Ambur", "Natrampalli", "Tirupathur", "Vaniyambadi"],
    "Tiruppur": ["Avinashi", "Dharapuram", "Kangeyam", "Madathukulam", "Palladam", "Tiruppur North", "Tiruppur South", "Udumalaipettai", "Uthukuli"],
    "Tiruvallur": ["Avadi", "Gummidipoondi", "Pallipattu", "Ponneri", "Poonamallee", "R K Pet", "Tiruttani", "Tiruvallur", "Uthukkottai"],
    "Tiruvannamalai": ["Arani", "Chengam", "Chetpet", "Jamunamarathur", "Kalasapakkam", "Kilpennathur", "Polur", "Thandarampattu", "Tiruvannamalai", "Vandavasi", "Vembakkam"],
    "Tiruvarur": ["Kodavasal", "Koothanallur", "Mannargudi", "Nannilam", "Needamangalam", "Thiruthuraipoondi", "Tiruvarur", "Valangaiman"],
    "Vellore": ["Gudiyatham", "Kaniyambadi", "Katpadi", "Pernampattu", "Vellore"],
    "Viluppuram": ["Gingee", "Kandachipuram", "Marakkanam", "Melmalayanur", "Tindivanam", "Tirukkoyilur", "Vikravandi", "Villupuram"],
    "Virudhunagar": ["Aruppukkottai", "Kariyapatti", "Rajapalayam", "Sathur", "Sivakasi", "Srivilliputhur", "Tiruchuli", "Vembakottai", "Virudhunagar", "Watrap"]
}

for d in TN_DATA:
    TN_DATA[d].sort()
    TN_DATA[d].append("Other / General")

# ==========================================
# 3. BACKEND LOGIC
# ==========================================
DB_FILE = "tn_civic_final_deploy_otp.csv"

def init_db():
    if not os.path.exists(DB_FILE):
        df = pd.DataFrame(columns=["ID", "Name", "Mobile", "Email", "District", "Taluk", "Dept", "Reason", "Priority", "Status", "Desc", "Date", "TargetDate", "Feedback", "OTP", "Proof", "ProofStatus"])
        df.to_csv(DB_FILE, index=False)

def load_data():
    return pd.read_csv(DB_FILE)

def save_data(df):
    df.to_csv(DB_FILE, index=False)

def send_resolution_email(user_email, complaint_id, resolution_note):
    print(f"📧 [EMAIL SENT] To: {user_email} | Subject: Issue {complaint_id} Solved | Body: {resolution_note}")
    return True

# ----------------------------------------------------
def ai_engine(text: str) -> tuple[str, str, str]:
    """
    Analyzes grievance text to determine the responsible department, 
    root cause (reason), and priority level using Regex boundary matching.
    """
    text = text.lower()
    
    # 1. EXPANDED VOCABULARY (Added TN-specific terms like TNEB, VAO, TNSTC, etc.)
    vocab = {
        "Electricity": ["electricity", "power", "meter", "current", "pole", "transformer", "voltage", "eb", "street light", "wire", "shock", "short circuit", "blackout", "eb bill", "powercut", "tneb"],
        "Police / Law & Order": ["police", "theft", "crime", "robbery", "murder", "traffic", "bribe", "assault", "stolen", "missing", "fight", "accident", "harassment", "fir", "station"],
        "Municipal & Water": ["water", "drainage", "garbage", "waste", "mosquito", "sewage", "drinking water", "sanitation", "dustbin", "corporation", "municipality", "pipe leak", "borewell", "panchayat"],
        "Health": ["hospital", "doctor", "medicine", "ambulance", "vaccine", "covid", "dengue", "fever", "clinic", "disease", "health hazard", "phc", "medical"],
        "Roads": ["road", "pothole", "bridge", "repair", "tar", "damaged", "highway", "pavement", "street", "block"],
        "Transport": ["bus", "driver", "ticket", "license", "rto", "conductor", "depot", "transport", "tnstc"],
        "Education": ["school", "college", "teacher", "fees", "student", "headmaster", "exam", "scholarship", "education", "syllabus"],
        "Ration/Civil Supplies": ["ration", "rice", "sugar", "card", "shop", "oil", "smuggling", "civil supplies", "pds", "smart card"],
        "Revenue": ["patta", "chitta", "land", "certificate", "flood", "disaster", "relief", "income certificate", "community certificate", "tahsildar", "collector", "vao"]
    }
    
    best_dept = "General / Uncategorized" # Safest fallback
    max_score = 0
    
    # 2. OPTIMIZED REGEX MATCHING (Much faster than looping word-by-word)
    for dept, keywords in vocab.items():
        # Creates a single fast pattern per department, e.g., \b(water|drainage|garbage)\b
        pattern = r'\b(?:' + '|'.join(map(re.escape, keywords)) + r')\b'
        
        # Count total keyword matches in the text
        matches = re.findall(pattern, text)
        score = len(matches)
        
        if score > max_score:
            max_score = score
            best_dept = dept
            
    # 3. PRIORITY OVERRIDES
    priority = "Medium"
    critical_words = ["urgent", "danger", "death", "fire", "emergency", "blood", "shock", "accident", "murder", "robbery", "sparking", "suicide", "critical"]
    
    critical_pattern = r'\b(?:' + '|'.join(map(re.escape, critical_words)) + r')\b'
    if re.search(critical_pattern, text): 
        priority = "High"
        
    # Force high priority for police/law matters
    if best_dept == "Police / Law & Order": 
        priority = "High"
        
    # 4. REASON EXTRACTION
    reason = "General Inquiry"
    infra_words = ["repair", "broken", "damaged", "not working", "leak", "cut", "pothole", "outage"]
    delay_words = ["delay", "wait", "pending", "not issued", "bribe", "ignored", "no response"]
    
    if re.search(r'\b(?:' + '|'.join(map(re.escape, infra_words)) + r')\b', text):
        reason = "Infrastructure Failure"
    elif re.search(r'\b(?:' + '|'.join(map(re.escape, delay_words)) + r')\b', text):
        reason = "Administrative Delay"
        
    return best_dept, reason, priority
# ----------------------------------------------------

def chatbot_response(query):
    query = query.lower()
    df = load_data()
    
    id_match = re.search(r'tn-\d{5}', query)
    if id_match:
        tid = id_match.group(0).upper()
        row = df[df['ID'] == tid]
        if not row.empty:
            status = row.iloc[0]['Status']
            color = "🟢" if status == "Solved" else "🟡"
            note = row.iloc[0]['Feedback'] if pd.notna(row.iloc[0]['Feedback']) else "In progress"
            return f"**Status Update for {tid}:**\n\n- **Current Status:** {color} {status}\n- **Department:** {row.iloc[0]['Dept']}\n- **Resolution Note:** {note}"
        else:
            return f"❌ ID {tid} not found in our records."

    if any(w in query for w in ["how", "process", "work"]):
        return "**How it works:**\n1. Submit a complaint.\n2. AI routes it to the State Secretariat.\n3. It is verified and sent to your District/Taluk.\n4. You receive an email once solved."
    elif "time" in query or "long" in query:
        return "**Standard Resolution Times:**\n- **Electricity/Police:** 4-12 Hours\n- **Water/Municipal:** 24-48 Hours\n- **Roads/Infrastructure:** 7-14 Days"
    elif any(w in query for w in ["contact", "call", "phone"]):
        return "**Emergency Contacts:**\n- CM Cell: 1100\n- Police: 100\n- Fire: 101"
    
    return "🤖 I'm your Civic Assistant. You can ask me to **'Track TN-12345'** or ask about **'Resolution times'**."

# ==========================================
# 4. APP ROUTING & STATE MANAGEMENT
# ==========================================
if 'page' not in st.session_state: st.session_state.page = "LOGIN"
if 'chat_log' not in st.session_state: st.session_state.chat_log = []
if 'certificate_id' not in st.session_state: st.session_state.certificate_id = None

if 'cit_taluks' not in st.session_state: st.session_state.cit_taluks = TN_DATA["Chennai"] 
if 'login_taluks' not in st.session_state: st.session_state.login_taluks = TN_DATA["Chennai"]

def update_cit_taluks():
    st.session_state.cit_taluks = TN_DATA[st.session_state.c_dist_key]

def update_login_taluks():
    st.session_state.login_taluks = TN_DATA[st.session_state.l_dist_key]

init_db()

# --- SIDEBAR (CENTERED LOGO & LANGUAGE) ---
with st.sidebar:
    st.session_state.lang = st.radio("🌐 Language / மொழி", ["English", "Tamil"])
    st.divider()

if st.session_state.page != "LOGIN":
    with st.sidebar:
        st.markdown(f"<div style='text-align: center;'><img src='{TN_LOGO_URL}' width='130'></div>", unsafe_allow_html=True)
        st.markdown("<h3 style='text-align: center; color: #b45309;'>TN CivicIntel</h3>", unsafe_allow_html=True)
        st.markdown(f"<p style='text-align: center; font-size: 0.9em;'><i>{_t('Efficient. Transparent. Accountable.')}</i></p>", unsafe_allow_html=True)
        st.divider()
        st.write(f"{_t('Logged in as:')} **{st.session_state.page.replace('_', ' ')}**")
        if st.button(_t("🚪 Logout"), use_container_width=True):
            st.session_state.page = "LOGIN"
            st.rerun()

# --- LOGIN PAGE ---
if st.session_state.page == "LOGIN":
    st.write("")
    st.write("")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown(f"""
        <div class='login-box'>
            <img src="{TN_LOGO_URL}" class="centered-img">
            <h2 class='login-title'>TN CivicIntel</h2>
            <p class='slogan'>{_t('Bridging the Government & The People')}</p>
            <hr style="border-top: 1px solid #e2e8f0; margin: 20px 0;">
        </div>
        """, unsafe_allow_html=True)
        
        st.write("") 
        
        with st.container(border=True):
            st.subheader(_t("🔐 Secure Portal Login"))
            user_type = st.selectbox(_t("Select Designation"), [_t("👤 Citizen"), _t("👮 State Secretariat"), _t("🏛️ District Collector"), _t("👷 Taluk Officer"), _t("🚓 Director General of Police (DGP)"), _t("📊 CM Cell")])
            
            login_dist = None
            login_taluk = None
            
            if user_type == _t("🏛️ District Collector"):
                login_dist = st.selectbox(_t("District Jurisdiction"), list(DISTRICT_COORDS.keys()))
            elif user_type == _t("👷 Taluk Officer"):
                c_d, c_t = st.columns(2)
                with c_d: 
                    login_dist = st.selectbox(_t("District"), list(DISTRICT_COORDS.keys()), key="l_dist_key", on_change=update_login_taluks)
                with c_t: 
                    login_taluk = st.selectbox(_t("Taluk"), st.session_state.login_taluks)

            uid = st.text_input(_t("Username"))
            pwd = st.text_input(_t("Password"), type="password")
            
            if st.button(_t("Login to Dashboard"), type="primary"):
                if user_type == _t("👤 Citizen") and uid == "user": st.session_state.page = "CITIZEN"
                elif user_type == _t("👮 State Secretariat") and uid == "state": st.session_state.page = "ADMIN_STATE"
                elif user_type == _t("🏛️ District Collector") and uid == "district": 
                    st.session_state.page = "ADMIN_DISTRICT"
                    st.session_state.user_district = login_dist
                elif user_type == _t("👷 Taluk Officer") and uid == "taluk": 
                    st.session_state.page = "ADMIN_TALUK"
                    st.session_state.user_district = login_dist
                    st.session_state.user_taluk = login_taluk
                elif user_type == _t("🚓 Director General of Police (DGP)") and uid == "dgp": 
                    st.session_state.page = "ADMIN_DGP"
                elif user_type == _t("📊 CM Cell") and uid == "cm": st.session_state.page = "CM_CELL"
                else: st.error("❌ Invalid Credentials")
                
                if st.session_state.page != "LOGIN": st.rerun()
            
            st.markdown("<div style='text-align:center; font-size:0.8rem; color:#94a3b8; margin-top:10px;'>Demo Access: user / state / district / taluk / dgp / cm</div>", unsafe_allow_html=True)

# --- CITIZEN PORTAL ---
elif st.session_state.page == "CITIZEN":
    st.markdown(f"## {_t('👤 Public Grievance Portal')}")
    st.markdown(f"<p class='slogan'>{_t('Your Voice, Our Action.')}</p>", unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs([_t("📝 File a Complaint"), _t("📂 Track Status (View OTP)"), _t("🤖 Civic AI Assistant")])
    
    with tab1:
        c1, c2 = st.columns([2, 1])
        with c1:
            st.info(_t("💡 Smart Routing: Describe your issue clearly. Our AI will automatically route it to the correct department."))
            with st.container(border=True):
                st.subheader(_t("Lodge a Grievance"))
                col_a, col_b = st.columns(2)
                dist = col_a.selectbox(_t("District"), list(TN_DATA.keys()), key="c_dist_key", on_change=update_cit_taluks)
                taluk = col_b.selectbox(_t("Taluk"), st.session_state.cit_taluks)

                with st.form("complain_form"):
                    name = st.text_input(_t("Your Name"))
                    mobile = st.text_input(_t("Mobile Number (Required for OTP)"), max_chars=10)
                    email = st.text_input(_t("Email Address"))
                    desc = st.text_area(_t("Complaint Details"), height=150)
                    
                    if st.form_submit_button(_t("🚀 Submit Complaint")):
                        if desc and email and mobile:
                            d, r, p = ai_engine(desc)
                            new_id = f"TN-{random.randint(10000,99999)}"
                            new_otp = random.randint(1000, 9999) 
                            target = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
                            df = load_data()
                            
                            new_row = {
                                "ID": new_id, "Name": name, "Mobile": mobile, "Email": email, "District": dist, "Taluk": taluk, 
                                "Dept": d, "Reason": r, "Priority": p, "Status": "New Grievance", "Desc": desc, 
                                "Date": datetime.now().strftime("%Y-%m-%d"), "TargetDate": target, "Feedback": "",
                                "OTP": new_otp, "Proof": "", "ProofStatus": "None"
                            }
                            
                            df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
                            save_data(df)
                            st.success(f"Complaint Registered! Reference ID: {new_id}")
                        else:
                            st.warning(_t("Please fill all details."))
        with c2:
            st.image(CITY_IMG_URL, caption=_t("Building a Smarter Tamil Nadu"))

    with tab2:
        df = load_data()
        st.subheader(_t("Your Grievance History"))
        user_records = df  # In a real app, you would filter by the logged-in user's mobile/email. Using all for demo.
        if not user_records.empty:
            for index, row in user_records.iterrows():
                with st.container(border=True):
                    s_cls = "badge-solved" if "Solved" in row['Status'] else "badge-pending"
                    c_1, c_2, c_3 = st.columns([1, 4, 1])
                    with c_1:
                        st.markdown(f"**{row['ID']}**")
                    with c_2:
                        st.markdown(f"**{row['Dept']}** - {row['Taluk']}")
                        st.caption(f"{row['Date']} | {row['Desc'][:50]}...")
                        if row['Status'] != "Solved":
                            st.markdown(f"<span class='otp-display'>🔐 OTP: {row['OTP']}</span>", unsafe_allow_html=True)
                        else:
                            if pd.notna(row['Proof']) and row['Proof']:
                                st.info(f"Resolved via Proof: {row['Proof']}")
                    with c_3:
                        st.markdown(f"<span class='{s_cls}'>{row['Status']}</span>", unsafe_allow_html=True)
                        
                        if row['Status'] == "Solved":
                            if st.button(_t("View Certificate"), key=f"btn_{row['ID']}"):
                                st.session_state.certificate_id = row['ID']

                if st.session_state.certificate_id == row['ID']:
                    st.markdown("---")
                    st.balloons()
                    st.markdown(f"""
                    <div style="background: #f0fdf4; border: 4px double #166534; padding: 40px; border-radius: 10px; margin: 20px 0; text-align: center; max-width: 800px; margin-left: auto; margin-right: auto; box-shadow: 0 10px 25px rgba(0,0,0,0.1);">
                        <img src="{TN_LOGO_URL}" width="80">
                        <h2 style="color:#166534; font-family:'Times New Roman'; margin-top: 20px;">Certificate of Resolution</h2>
                        <h4 style="color:#0f766e;">Government of Tamil Nadu</h4>
                        <hr style="border-top: 1px solid #bbf7d0; margin: 20px 0;">
                        <p style="font-size: 1.1em;">This is to officially certify that grievance <b>{row['ID']}</b> filed by <b>{row['Name']}</b> has been successfully resolved.</p>
                        <br>
                        <div style="text-align:left; background: rgba(255,255,255,0.6); padding: 15px; border-radius: 8px;">
                            <p><b>📍 District:</b> {row['District']}</p>
                            <p><b>🏢 Department:</b> {row['Dept']}</p>
                            <p><b>💬 Official Remarks:</b> {row['Feedback']}</p>
                        </div>
                        <br><br>
                        <p style="text-align:right; font-weight:bold; color: #1e3a8a; font-family:'Times New Roman';">
                            Authorized Signatory<br>
                            Taluk Officer, {row['Taluk']}
                        </p>
                    </div>
                    """, unsafe_allow_html=True)
                    if st.button(_t("Close Certificate")):
                        st.session_state.certificate_id = None
                        st.rerun()

        else:
            st.info(_t("No records found."))

    with tab3:
        st.subheader(_t("🤖 Civic AI Assistant"))
        u_in = st.text_input(_t("Ask a question:"))
        if st.button(_t("Send Message")):
            ans = chatbot_response(u_in)
            st.session_state.chat_log.append(("User", u_in))
            st.session_state.chat_log.append(("Bot", ans))
        for role, txt in st.session_state.chat_log[::-1]:
            cls = "chat-user" if role == "User" else "chat-bot"
            st.markdown(f"<div class='{cls}'>{txt}</div>", unsafe_allow_html=True)

# --- STATE SECRETARIAT ---
elif st.session_state.page == "ADMIN_STATE":
    st.markdown(f"## 👮 {_t('👮 State Secretariat')} Dashboard")
    df = load_data()
    
    c1, c2, c3 = st.columns(3)
    c1.metric(_t("Total Complaints"), len(df))
    c2.metric(_t("Pending Verification"), len(df[df['Status'] == "New Grievance"]), delta_color="inverse")
    c3.metric(_t("Districts Active"), len(df['District'].unique()))
    st.divider()
    
    sel_dist = st.selectbox(_t("🌍 Filter by District"), [_t("All Districts")] + list(DISTRICT_COORDS.keys()))
    # Map back translated "All Districts" to logic
    actual_sel_dist = "All Districts" if sel_dist == _t("All Districts") else sel_dist
    view_df = df[df['District'] == actual_sel_dist] if actual_sel_dist != "All Districts" else df
        
    tab1, tab2 = st.tabs([_t("🚀 Action Required"), _t("📋 Master Database")])
    with tab1:
        pending = view_df[view_df['Status'] == "New Grievance"]
        if not pending.empty:
            for i, row in pending.iterrows():
                with st.expander(f"🔴 {row['ID']} | {row['District']} ({row['Dept']})", expanded=True):
                    c_a, c_b = st.columns([3, 1])
                    with c_a:
                        st.write(f"**{_t('Description:')}** {row['Desc']}")
                        st.info(f"{_t('🚨 Priority')}: **{row['Priority']}**")
                    with c_b:
                        if st.button(_t("✅ Forward"), key=row['ID'], type="primary"):
                            if row['Dept'] == "Police / Law & Order":
                                df.loc[df['ID'] == row['ID'], 'Status'] = "Forwarded to DGP"
                                st.toast("Sent to DGP Crime Control", icon="🚨")
                            else:
                                df.loc[df['ID'] == row['ID'], 'Status'] = "Forwarded to District"
                            save_data(df)
                            st.rerun()
        else:
            st.success(_t("No pending assignments."))

    with tab2:
        st.dataframe(view_df, use_container_width=True)

# --- DISTRICT COLLECTOR ---
elif st.session_state.page == "ADMIN_DISTRICT":
    st.markdown(f"## 🏛️ {_t('🏛️ District Collector')}: {st.session_state.user_district}")
    df = load_data()
    
    tab1, tab2 = st.tabs([_t("Tasks Assignment"), _t("🛡️ Review Proofs (Force Close)")])
    
    with tab1:
        pending = df[(df['District'] == st.session_state.user_district) & (df['Status'] == "Forwarded to District")]
        if not pending.empty:
            for i, row in pending.iterrows():
                with st.container(border=True):
                    c1, c2 = st.columns([3, 1])
                    with c1:
                        st.markdown(f"**ID:** {row['ID']}")
                        st.write(row['Desc'])
                        st.caption(f"{_t('Taluk')}: {row['Taluk']}")
                    with c2:
                        if st.button(_t("Assign to Taluk Officer"), key=row['ID']):
                            df.loc[df['ID'] == row['ID'], 'Status'] = "Assigned to Taluk"
                            save_data(df)
                            st.rerun()
        else:
            st.success(_t("No pending assignments."))

    with tab2:
        proof_pending = df[(df['District'] == st.session_state.user_district) & (df['ProofStatus'] == "Pending Approval")]
        if not proof_pending.empty:
            for i, row in proof_pending.iterrows():
                with st.expander(f"📸 Review Proof for {row['ID']}", expanded=True):
                    st.write(f"**Issue:** {row['Desc']}")
                    st.write(f"**Proof/Remarks:** {row['Proof']}")
                    c_yes, c_no = st.columns(2)
                    with c_yes:
                        if st.button(_t("✅ Approve & Close"), key=f"app_{row['ID']}"):
                            df.loc[df['ID'] == row['ID'], 'Status'] = "Solved"
                            df.loc[df['ID'] == row['ID'], 'ProofStatus'] = "Approved"
                            save_data(df)
                            st.rerun()
                    with c_no:
                        if st.button(_t("❌ Reject (Send Back)"), key=f"rej_{row['ID']}"):
                            df.loc[df['ID'] == row['ID'], 'Status'] = "Assigned to Taluk"
                            df.loc[df['ID'] == row['ID'], 'ProofStatus'] = "Rejected"
                            save_data(df)
                            st.rerun()
        else:
             st.success(_t("No records found."))

# --- TALUK OFFICER ---
elif st.session_state.page == "ADMIN_TALUK":
    st.markdown(f"## 👷 {_t('👷 Taluk Officer')}: {st.session_state.user_taluk}")
    df = load_data()
    my_tasks = df[(df['District'] == st.session_state.user_district) & (df['Taluk'] == st.session_state.user_taluk) & (df['Status'] == "Assigned to Taluk")]
    
    if not my_tasks.empty:
        st.write(f"### {_t('🛠️ Field Work Tasks')}")
        for i, row in my_tasks.iterrows():
            with st.expander(f"🟡 {row['ID']} | {row['Dept']} | 📞 {row['Mobile']}", expanded=True):
                st.write(f"**Issue:** {row['Desc']}")
                
                method = st.radio(_t("Choose Verification:"), [_t("🔐 Verify via User OTP"), _t("📸 Upload Proof (User Unreachable)")], key=f"rad_{row['ID']}")
                
                if method == _t("🔐 Verify via User OTP"):
                    otp_in = st.number_input(_t("Enter Citizen OTP"), min_value=0, max_value=9999, key=f"otp_{row['ID']}")
                    note = st.text_input(_t("Final Remarks"), key=f"note_{row['ID']}")
                    if st.button(_t("Verify & Close"), key=f"btn_otp_{row['ID']}"):
                        if int(otp_in) == int(row['OTP']):
                            df.loc[df['ID'] == row['ID'], 'Status'] = "Solved"
                            df.loc[df['ID'] == row['ID'], 'Feedback'] = note
                            save_data(df)
                            send_resolution_email(row['Email'], row['ID'], note)
                            st.success(_t("Case Closed Successfully!"))
                            st.rerun()
                        else:
                            st.error(_t("Invalid OTP!"))
                elif method == _t("📸 Upload Proof (User Unreachable)"):
                    proof_text = st.text_input(_t("Proof link / Remarks"), key=f"proof_{row['ID']}")
                    if st.button(_t("Submit Proof"), key=f"btn_prf_{row['ID']}"):
                        df.loc[df['ID'] == row['ID'], 'Proof'] = proof_text
                        df.loc[df['ID'] == row['ID'], 'ProofStatus'] = "Pending Approval"
                        save_data(df)
                        st.rerun()
    else:
        st.success(_t("No pending assignments."))

# --- NEW: DGP / CRIME CONTROL DASHBOARD ---
elif st.session_state.page == "ADMIN_DGP":
    st.markdown(f"## 🚓 {_t('🚨 Crime Records (DGP)')} Dashboard")
    st.markdown(f"<p style='color:#991b1b; font-weight:bold;'>{_t('High Priority Crime & Theft Cases Bypass Interface')}</p>", unsafe_allow_html=True)
    df = load_data()
    
    crime_tasks = df[df['Status'] == "Forwarded to DGP"]
    
    if not crime_tasks.empty:
        for i, row in crime_tasks.iterrows():
            with st.container(border=True):
                st.markdown(f"### 🛑 Case ID: {row['ID']} | 📍 {row['District']} - {row['Taluk']}")
                st.write(f"**Complainant:** {row['Name']} (📞 {row['Mobile']})")
                st.error(f"**Crime Report:** {row['Desc']}")
                
                c1, c2 = st.columns(2)
                with c1:
                    otp_in = st.text_input(_t("Complainant OTP Verification"), key=f"dgp_otp_{row['ID']}")
                with c2:
                    note = st.text_input(_t("Police Action Taken"), key=f"dgp_note_{row['ID']}")
                
                if st.button("✅ " + _t("Verify & Close"), key=f"dgp_btn_{row['ID']}", type="primary"):
                    if str(otp_in) == str(row['OTP']):
                        df.loc[df['ID'] == row['ID'], 'Status'] = "Solved"
                        df.loc[df['ID'] == row['ID'], 'Feedback'] = "Police Action: " + note
                        save_data(df)
                        st.balloons()
                        st.rerun()
                    else:
                        st.error(_t("Invalid OTP Authentication."))
    else:
        st.success(_t("No active high-priority crime cases pending."))

# --- CM CELL (INTEGRATED ADVANCED DASHBOARD) ---
elif st.session_state.page == "CM_CELL":
    cm_title = _t("Chief Minister's Dashboard")
    st.markdown(f"## 📊 {cm_title}")
    st.markdown(f"<p class='slogan'>{_t('Monitoring Governance. Ensuring Results.')}</p>", unsafe_allow_html=True)
    
    df = load_data()
    
    # 1. KPI CARDS
    k1, k2, k3, k4 = st.columns(4)
    k1.metric(_t("Total Grievances"), len(df))
    k2.metric(_t("Solved"), len(df[df['Status']=="Solved"]), delta_color="normal")
    k3.metric(_t("Pending"), len(df[df['Status']!="Solved"]), delta_color="inverse")
    high_pri = len(df[df['Priority'] == "High"])
    k4.metric(_t("High Priority"), high_pri, delta_color="inverse" if high_pri > 0 else "normal")
    
    st.divider()

    if not df.empty:
        # 2. CHARTS ROW 1
        c1, c2 = st.columns([2, 1])
        with c1:
            st.subheader(_t("📈 Grievance Trends"))
            daily_counts = df.groupby('Date').size().reset_index(name='Counts')
            fig_line = px.line(daily_counts, x='Date', y='Counts', markers=True, template="plotly_white")
            fig_line.update_traces(line_color='#0f766e')
            st.plotly_chart(fig_line, use_container_width=True)
        
        with c2:
            st.subheader(_t("🚨 Priority"))
            p_counts = df['Priority'].value_counts()
            fig_donut = px.pie(values=p_counts.values, names=p_counts.index, hole=0.5, color_discrete_sequence=['#ef4444', '#f59e0b', '#10b981'])
            st.plotly_chart(fig_donut, use_container_width=True)

        # 3. CHARTS ROW 2
        c3, c4 = st.columns(2)
        with c3:
            st.subheader(_t("Department Load"))
            dept_counts = df['Dept'].value_counts()
            fig_pie = px.pie(values=dept_counts.values, names=dept_counts.index, color_discrete_sequence=px.colors.qualitative.Prism)
            st.plotly_chart(fig_pie, use_container_width=True)
            
        with c4:
            st.subheader(_t("District Performance"))
            fig_bar = px.bar(df, x='District', color='Status', color_discrete_map={"Solved": "#10b981", "New Grievance": "#ef4444"}, barmode='group')
            st.plotly_chart(fig_bar, use_container_width=True)
        
        # 4. CRITICAL ALERTS SECTION
        st.subheader(_t("⚠️ Critical / SLA Breaches (Over 7 Days)"))
        critical_df = df[(df['Priority'] == 'High') & (df['Status'] != 'Solved')]
        if not critical_df.empty:
            st.dataframe(critical_df[['ID', 'District', 'Dept', 'Date', 'Desc']], use_container_width=True)
        else:
            st.success("No critical SLA breaches detected.")

    else:
        st.info(_t("No data available for visualization yet."))

    st.write(f"### {_t('📥 Export Data')}")
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(_t("Download CSV Report"), data=csv, file_name="cm_report.csv", mime="text/csv")