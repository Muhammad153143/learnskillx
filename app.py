import os
import smtplib
import ssl
import json
import base64
import time
from pathlib import Path
from datetime import date, datetime, timedelta
from email.message import EmailMessage
from email.utils import formatdate, make_msgid, parseaddr

import pandas as pd
import plotly.express as px
import streamlit as st
from pymongo import MongoClient, ReplaceOne
from pymongo.errors import (
    ConfigurationError,
    OperationFailure,
    ServerSelectionTimeoutError,
)
from pymongo.server_api import ServerApi


st.set_page_config(
    page_title="LearnSkillX | Smart Fee Defaulter Analytics",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

APP_DIR = Path(__file__).resolve().parent
LOGO_PATH = APP_DIR / "assets" / "learnskillx-emblem.png"

DEMO_USERS = {
    "admin": {"password": "admin123", "role": "Admin"},
}

DOMAIN_OPTIONS = [
    "Artificial Intelligence", "Data Science", "Cloud Computing",
    "Cyber Security", "Web Development", "Finance", "Human Resources",
    "Marketing", "Biotechnology", "General",
]
DEPARTMENT_OPTIONS = ["Engineering", "Management", "Science", "Arts", "Commerce"]
BATCH_OPTIONS = ["2022", "2023", "2024", "2025", "2026"]
EDUCATION_OPTIONS = [
    "B.Tech CS", "B.Tech IT", "B.Tech Mech", "B.Tech Civil", "BBA",
    "MBA Finance", "MBA HR", "B.Sc Physics", "B.Sc Biotech", "M.Sc Maths",
    "BA English", "MA History", "Fine Arts", "B.Com", "M.Com", "CA Foundation",
]
FOLLOW_UP_OPTIONS = [
    "Not Contacted", "Reminder Sent", "Parent Called", "Final Warning", "Cleared"
]
FILTER_KEYS = [
    "batch_filter", "department_filter", "education_filter", "domain_filter",
    "status_filter", "risk_filter", "installment_status_filter", "search_query",
    "table_inst_status", "table_inst_domain", "table_inst_risk", "table_inst_due",
    "history_action_filter", "history_user_filter", "history_search",
]
AUDIT_COLUMNS = [
    "Student ID", "Student Name", "Gender", "Email", "Phone Number",
    "Emergency Phone Number", "Batch", "Department", "Education", "Domain",
    "Total Fee", "Number of Installments", "Follow-up Status", "Remarks",
    "Installment 1 Amount", "Installment 1 Due Date", "Installment 1 Paid Amount",
    "Installment 2 Amount", "Installment 2 Due Date", "Installment 2 Paid Amount",
    "Installment 3 Amount", "Installment 3 Due Date", "Installment 3 Paid Amount",
]


def professional_css():
    return f"""
    <style>
    :root {{
      --bg:#1688b4; --card:#ffffff; --text:#102a43; --muted:#627d98;
      --border:#dce7ee; --input:#ffffff; --primary:#087f9c;
      --primary-dark:#00677f; --navy:#073b57; --success:#2f9e44;
      --danger:#d92d20; --warning:#f08c00; --lime:#82c91e; --orange:#ff922b;
    }}
    #MainMenu, footer {{visibility:hidden}}
    header[data-testid="stHeader"] {{
      background:rgba(11,105,145,.92)!important;
      border-bottom:1px solid rgba(255,255,255,.16)!important;
      backdrop-filter:blur(12px);
    }}
    html,body,.stApp,[data-testid="stAppViewContainer"] {{
      background:
        radial-gradient(circle at 92% 2%,rgba(90,181,235,.42) 0 150px,transparent 151px),
        linear-gradient(135deg,#117da6 0%,#1688b4 55%,#218fc5 100%)!important;
      background-attachment:fixed!important;color:var(--text)!important;
      font-family:Inter,"Segoe UI",system-ui,sans-serif!important;
    }}
    [data-testid="stSidebar"], [data-testid="stSidebar"] > div {{
      background:linear-gradient(180deg,#073b57 0%,#075985 58%,#087f9c 100%)!important;
      color:#f9fafb!important;
    }}
    [data-testid="stSidebar"] {{
      display:block!important; visibility:visible!important; opacity:1!important;
      min-width:310px!important; width:310px!important;
      transform:none!important; margin-left:0!important;
      border-right:0!important; box-shadow:8px 0 30px rgba(16,24,40,.08)!important;
    }}
    [data-testid="stSidebarContent"] {{
      display:block!important; visibility:visible!important; opacity:1!important;
      padding-top:1rem!important;
    }}
    [data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,[data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,[data-testid="stSidebar"] span {{
      color:#f9fafb!important;
    }}
    [data-testid="stSidebar"] hr {{border-color:#344054!important}}
    .stApp p,.stApp label,.stApp span,.stApp div,h1,h2,h3,h4 {{
      color:var(--text);
    }}
    .block-container {{
      max-width:1440px!important; padding:2rem 2.3rem 3rem!important;
    }}
    .block-container > div > div > h1,
    .block-container > div > div > h2,
    .block-container > div > div > h3 {{
      color:#ffffff!important;text-shadow:0 2px 8px rgba(4,55,78,.2)!important;
    }}
    .hero {{
      position:relative; overflow:hidden; padding:42px 44px; border-radius:22px;
      margin-bottom:26px; text-align:left;
      background:linear-gradient(118deg,#073b57 0%,#087f9c 54%,#1e88e5 100%);
      box-shadow:0 18px 44px rgba(7,59,87,.18);
      border:1px solid rgba(255,255,255,.12);
    }}
    .hero:after {{
      content:""; position:absolute; width:290px; height:290px; right:-75px; top:-125px;
      border-radius:50%; background:rgba(255,255,255,.09);
    }}
    .hero,.hero * {{color:#fff!important}}
    .hero h1 {{
      margin:0 0 10px!important; font-size:2.35rem!important; letter-spacing:-.04em!important;
    }}
    .hero p {{margin:.35rem 0!important;color:#dbeafe!important;font-size:1.02rem!important}}
    .brand-hero {{
      display:grid;grid-template-columns:190px 1fr;gap:30px;align-items:center;
      position:relative;z-index:2;
    }}
    .brand-logo-shell {{
      background:#ffffff;border-radius:20px;padding:12px;
      box-shadow:0 12px 32px rgba(7,59,87,.24);
      border:1px solid rgba(255,255,255,.7);
    }}
    .brand-logo-shell img {{
      display:block;width:100%;height:155px;object-fit:contain;border-radius:12px;
    }}
    .brand-kicker {{
      display:inline-flex;align-items:center;gap:8px;padding:7px 12px;
      border:1px solid rgba(255,255,255,.28);border-radius:999px;
      background:rgba(255,255,255,.12);font-size:.78rem;font-weight:800;
      text-transform:uppercase;letter-spacing:.08em;margin-bottom:12px;
    }}
    .brand-name {{
      font-size:3.05rem!important;font-weight:900!important;color:#ffffff!important;
      letter-spacing:-.055em;margin:0 0 5px!important;line-height:1!important;
    }}
    .brand-x {{
      display:inline-block!important;
      background:linear-gradient(135deg,#13b8c4 0%,#16a34a 42%,#b6d800 61%,#ff8a00 100%)!important;
      -webkit-background-clip:text!important;background-clip:text!important;
      color:transparent!important;-webkit-text-fill-color:transparent!important;
    }}
    .product-name {{
      color:#d9f99d!important;font-size:.88rem!important;font-weight:850!important;
      letter-spacing:.075em!important;text-transform:uppercase!important;
      margin:10px 0 7px!important;
    }}
    .sidebar-logo-shell {{
      background:#fff;border-radius:16px;padding:10px;margin:2px 0 20px;
      box-shadow:0 10px 24px rgba(0,0,0,.16);
    }}
    .sidebar-logo-shell img {{
      width:100%;height:150px;display:block;object-fit:contain;border-radius:10px;
    }}
    .card,.notice {{
      background:var(--card); border:1px solid var(--border); border-radius:16px;
      padding:22px; box-shadow:0 4px 14px rgba(16,24,40,.05); margin-bottom:14px;
    }}
    .metric-title {{
      font-size:.78rem!important;font-weight:750;color:var(--muted)!important;
      text-transform:uppercase;letter-spacing:.055em;
    }}
    .metric-value {{font-size:2rem;font-weight:800;letter-spacing:-.035em;margin-top:7px}}
    .notice-red {{border-left:6px solid #dc2626}}
    .notice-orange {{border-left:6px solid var(--orange)}}
    .notice-blue {{border-left:6px solid #1e88e5}}
    .notice-green {{border-left:6px solid var(--lime)}}
    .badge {{display:inline-block;padding:5px 11px;border-radius:999px;color:#fff!important;font-weight:800}}
    .paid,.low {{background:#16a34a}} .partial,.medium {{background:#f59e0b}}
    .pending {{background:#2563eb}} .overdue,.high {{background:#dc2626}}
    input,textarea,[data-baseweb="select"]>div {{
      background:var(--input)!important;color:var(--text)!important;
      -webkit-text-fill-color:var(--text)!important;border:1px solid #d0d5dd!important;
      border-radius:10px!important;min-height:42px!important;
    }}
    [role="listbox"] {{
      background:#ffffff!important;color:#101828!important;
      border:1px solid #d0d5dd!important;box-shadow:0 12px 28px rgba(16,24,40,.18)!important;
    }}
    [role="option"],[role="option"] * {{
      background:#ffffff!important;color:#101828!important;
      -webkit-text-fill-color:#101828!important;opacity:1!important;
      font-weight:650!important;text-shadow:none!important;
    }}
    [role="option"] {{
      min-height:42px!important;border-bottom:1px solid #eaecf0!important;
    }}
    [role="option"]:hover,[role="option"][aria-selected="true"] {{
      background:#eff4ff!important;color:#004eeb!important;
    }}
    [role="option"]:hover *,[role="option"][aria-selected="true"] * {{
      background:transparent!important;color:#004eeb!important;
      -webkit-text-fill-color:#004eeb!important;
    }}
    [data-baseweb="popover"],[data-baseweb="popover"] > div {{
      background:#ffffff!important;color:#101828!important;opacity:1!important;
    }}
    [data-baseweb="select"] input,
    [data-baseweb="select"] [data-testid="stMarkdownContainer"],
    [data-baseweb="select"] [data-testid="stMarkdownContainer"] p {{
      color:#101828!important;-webkit-text-fill-color:#101828!important;
      opacity:1!important;font-weight:650!important;text-shadow:none!important;
    }}
    .stButton>button,.stFormSubmitButton>button,.stDownloadButton>button {{
      background:var(--primary)!important;color:#fff!important;border:0!important;
      border-radius:10px!important;font-weight:700!important;min-height:42px!important;
      box-shadow:0 1px 2px rgba(16,24,40,.08)!important;
    }}
    .stButton>button *,.stFormSubmitButton>button *,.stDownloadButton>button * {{
      color:#fff!important;
    }}
    .stButton>button:hover,.stFormSubmitButton>button:hover,.stDownloadButton>button:hover {{
      background:var(--primary-dark)!important;transform:translateY(-1px);
    }}
    .stButton>button:disabled {{
      background:#98a2b3!important;color:#fff!important;opacity:.72!important;
    }}
    .stTabs [data-baseweb="tab-list"] {{
      gap:5px!important;background:#fff!important;border:1px solid var(--border)!important;
      border-radius:14px!important;padding:6px!important;margin-bottom:24px!important;
      box-shadow:0 2px 8px rgba(16,24,40,.04)!important;
    }}
    .stTabs [data-baseweb="tab"] {{
      border-radius:9px!important;padding:0 18px!important;height:46px!important;
      font-weight:700!important;color:#475467!important;
    }}
    .stTabs [aria-selected="true"] {{
      background:#e6f7fa!important;color:#087f9c!important;
    }}
    .stTabs [aria-selected="true"] * {{color:#087f9c!important}}
    [data-testid="stMetric"] {{
      background:#fff!important;border:1px solid var(--border)!important;border-radius:14px!important;
      padding:18px!important;box-shadow:0 3px 12px rgba(16,24,40,.04)!important;
    }}
    [data-testid="stMetricValue"] {{font-weight:800!important;letter-spacing:-.03em!important}}
    [data-testid="stDataFrame"],[data-testid="stTable"] {{
      border:1px solid var(--border);border-radius:14px;overflow:hidden;
      box-shadow:0 3px 12px rgba(16,24,40,.04);
    }}
    [data-testid="stForm"] {{
      background:#fff!important;border:1px solid var(--border)!important;
      border-radius:16px!important;padding:22px!important;
      box-shadow:0 4px 14px rgba(16,24,40,.05)!important;
    }}
    [data-testid="stAlert"] {{border-radius:12px!important}}
    h1,h2,h3 {{letter-spacing:-.025em!important}}
    h3 {{margin-top:1.1rem!important}}
    @media (max-width:850px) {{
      .brand-hero {{grid-template-columns:1fr;text-align:center}}
      .brand-logo-shell {{max-width:220px;margin:auto}}
      .hero {{padding:28px 24px}}
    }}
    </style>
    """


@st.cache_data
def logo_data_uri():
    if not LOGO_PATH.exists():
        return ""
    encoded = base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def brand_hero(subtitle, signed_in_text=""):
    logo_uri = logo_data_uri()
    logo_html = (
        f'<div class="brand-logo-shell"><img src="{logo_uri}" '
        'alt="LearnSkillX logo"></div>'
        if logo_uri else
        '<div class="brand-logo-shell">LearnSkillX</div>'
    )
    signed_in_html = f"<p>{signed_in_text}</p>" if signed_in_text else ""
    hero_html = f"""
        <div class="hero">
          <div class="brand-hero">
            {logo_html}
            <div>
              <div class="brand-kicker">Learn · Manage · Grow</div>
              <div class="brand-name">LearnSkill<span class="brand-x">X</span></div>
              <div class="product-name">💰 Smart Fee Defaulter Analytics Dashboard</div>
              <p>{subtitle}</p>
              {signed_in_html}
            </div>
          </div>
        </div>
    """.strip()
    st.html(hero_html)


def sidebar_brand():
    logo_uri = logo_data_uri()
    if logo_uri:
        st.sidebar.markdown(
            f'<div class="sidebar-logo-shell"><img src="{logo_uri}" '
            'alt="LearnSkillX logo"></div>',
            unsafe_allow_html=True,
        )


def clean_digits(value):
    return "".join(character for character in str(value or "") if character.isdigit())


def valid_local_phone(value, optional=False):
    digits = clean_digits(value)
    if optional and not digits:
        return True
    return len(digits) == 10


def get_secret(name, default=""):
    try:
        return str(st.secrets.get(name, default))
    except Exception:
        return str(os.getenv(name, default))


def mongodb_config():
    uri = get_secret("MONGODB_URI")
    return {
        "uri": uri,
        "database": get_secret("MONGODB_DATABASE", "learnskillx"),
        "students_collection": get_secret(
            "MONGODB_STUDENTS_COLLECTION", "students"
        ),
        "activity_collection": get_secret(
            "MONGODB_ACTIVITY_COLLECTION", "activity_history"
        ),
        "email_collection": get_secret(
            "MONGODB_EMAIL_COLLECTION", "email_history"
        ),
        "ready": bool(uri and "<db_password>" not in uri),
    }


@st.cache_resource
def create_mongodb_client(uri):
    return MongoClient(
        uri,
        server_api=ServerApi("1"),
        serverSelectionTimeoutMS=1200,
        connectTimeoutMS=1200,
        socketTimeoutMS=3000,
    )


def mongodb_error_message(error):
    if isinstance(error, OperationFailure):
        return (
            "MongoDB authentication or database permissions failed. Verify the Atlas "
            "database username, password, and read/write role."
        )
    if isinstance(error, ConfigurationError):
        return (
            "MongoDB connection-string or DNS configuration failed. Verify the Atlas "
            "SRV connection string."
        )
    if isinstance(error, ServerSelectionTimeoutError):
        return (
            "MongoDB Atlas could not be reached. Verify that the cluster is running and "
            "this computer's public IP is allowed in Atlas Network Access."
        )
    return "MongoDB Atlas connection failed temporarily. Please retry."


def mongodb_database():
    config = mongodb_config()
    if not config["ready"]:
        return None, "MongoDB Atlas configuration is missing."

    now = time.monotonic()
    retry_after = st.session_state.get("mongodb_retry_after", 0.0)
    if now < retry_after:
        return None, st.session_state.get(
            "mongodb_last_error", "MongoDB Atlas is temporarily unavailable."
        )

    try:
        client = create_mongodb_client(config["uri"])
        last_success = st.session_state.get("mongodb_last_success", 0.0)
        if st.session_state.get("database_connected") and now - last_success < 60:
            return client[config["database"]], ""

        client.admin.command("ping")
        st.session_state.database_connected = True
        st.session_state.mongodb_last_success = now
        st.session_state.pop("mongodb_retry_after", None)
        st.session_state.pop("mongodb_last_error", None)
        st.session_state.pop("database_warning", None)
        return client[config["database"]], ""
    except Exception as error:
        message = mongodb_error_message(error)
        st.session_state.database_connected = False
        st.session_state.mongodb_retry_after = now + 45
        st.session_state.mongodb_last_error = message
        return None, message


def mongo_safe(value):
    if isinstance(value, dict):
        return {str(key): mongo_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [mongo_safe(item) for item in value]
    if value is None:
        return None
    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass
    if hasattr(value, "item"):
        try:
            return value.item()
        except Exception:
            pass
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    return value


def mongodb_collection(name_key):
    database, error = mongodb_database()
    if database is None:
        return None, error
    config = mongodb_config()
    return database[config[name_key]], ""


def load_mongodb_records(name_key, sort_field=None):
    collection, error = mongodb_collection(name_key)
    if collection is None:
        return [], error
    try:
        cursor = collection.find({}, {"_id": 0})
        if sort_field:
            cursor = cursor.sort(sort_field, 1)
        return list(cursor), ""
    except Exception:
        return [], "MongoDB data could not be loaded."


def sync_students_to_mongodb(student_df):
    collection, error = mongodb_collection("students_collection")
    if collection is None:
        return False, error
    try:
        records = [
            mongo_safe(record)
            for record in student_df.to_dict(orient="records")
        ]
        operations = [
            ReplaceOne(
                {"Student ID": str(record["Student ID"])},
                record,
                upsert=True,
            )
            for record in records
        ]
        if operations:
            collection.bulk_write(operations, ordered=False)
        return True, ""
    except Exception:
        return False, "Student changes could not be saved to MongoDB Atlas."


def persist_session_students():
    success, error = sync_students_to_mongodb(st.session_state.df)
    st.session_state.database_connected = success
    if success:
        st.session_state.pop("database_warning", None)
    else:
        st.session_state.database_warning = error
    return success


def delete_student_from_mongodb(student_id):
    collection, error = mongodb_collection("students_collection")
    if collection is None:
        return False, error
    try:
        collection.delete_one({"Student ID": str(student_id)})
        return True, ""
    except Exception:
        return False, "Student could not be deleted from MongoDB Atlas."


def insert_mongodb_record(name_key, record):
    collection, error = mongodb_collection(name_key)
    if collection is None:
        return False, error
    try:
        collection.insert_one(mongo_safe(record))
        return True, ""
    except Exception:
        return False, "History could not be saved to MongoDB Atlas."


def secret_is_configured(value):
    clean_value = str(value or "").strip()
    placeholder_values = {
        "your_gmail@gmail.com",
        "your_16_character_app_password",
        "your college name",
    }
    return bool(clean_value) and clean_value.lower() not in placeholder_values


def valid_email_address(value):
    address = parseaddr(str(value or "").strip())[1]
    return bool(address and "@" in address and "." in address.rsplit("@", 1)[-1])


def gmail_config():
    config = {
        "sender_email": get_secret("GMAIL_SENDER_EMAIL"),
        "app_password": get_secret("GMAIL_APP_PASSWORD").replace(" ", ""),
        "smtp_host": get_secret("GMAIL_SMTP_HOST", "smtp.gmail.com"),
        "smtp_port": get_secret("GMAIL_SMTP_PORT", "465"),
        "college_name": get_secret("COLLEGE_NAME", "Your College Name"),
    }
    required_values = {
        "GMAIL_SENDER_EMAIL": config["sender_email"],
        "GMAIL_APP_PASSWORD": config["app_password"],
        "COLLEGE_NAME": config["college_name"],
    }
    config["missing_keys"] = [
        name for name, value in required_values.items()
        if not secret_is_configured(value)
    ]
    if (
        "GMAIL_SENDER_EMAIL" not in config["missing_keys"]
        and not valid_email_address(config["sender_email"])
    ):
        config["missing_keys"].append("GMAIL_SENDER_EMAIL (invalid)")
    try:
        config["smtp_port"] = int(config["smtp_port"])
    except (TypeError, ValueError):
        config["smtp_port"] = 465
        config["missing_keys"].append("GMAIL_SMTP_PORT")
    config["ready"] = not config["missing_keys"]
    return config


def send_gmail_message(recipient_email, subject, body):
    config = gmail_config()
    result = {"success": False, "message_id": "", "error": ""}
    if not valid_email_address(recipient_email):
        result["error"] = "Invalid or missing student email address."
        return result
    if not config["ready"]:
        result["error"] = (
            "Gmail configuration is incomplete. Missing: "
            + ", ".join(config["missing_keys"])
        )
        return result

    message = EmailMessage()
    message["From"] = config["sender_email"]
    message["To"] = str(recipient_email).strip()
    message["Subject"] = subject
    message["Date"] = formatdate(localtime=True)
    message["Message-ID"] = make_msgid(domain=config["sender_email"].split("@")[-1])
    message.set_content(body)
    try:
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL(
            config["smtp_host"], config["smtp_port"], context=context, timeout=30
        ) as server:
            server.login(config["sender_email"], config["app_password"])
            server.send_message(message)
        result["success"] = True
        result["message_id"] = str(message["Message-ID"])
    except smtplib.SMTPAuthenticationError:
        result["error"] = (
            "Gmail authentication failed. Use a Google App Password, not the normal "
            "Gmail account password."
        )
    except smtplib.SMTPRecipientsRefused:
        result["error"] = "Gmail rejected the recipient email address."
    except (smtplib.SMTPException, OSError, TimeoutError) as exc:
        result["error"] = f"Gmail SMTP error: {exc}"
    except Exception as exc:
        result["error"] = f"Unexpected email error: {exc}"
    return result


def as_date(value):
    if value in (None, "", "NaT", "N/A") or pd.isna(value):
        return None
    parsed = pd.to_datetime(value, errors="coerce")
    return None if pd.isna(parsed) else parsed.date()


def calculate_metrics(df):
    df = df.copy()
    today = date.today()
    required_base_columns = {
        "Student ID": "", "Student Name": "", "Gender": "", "Email": "",
        "Phone Number": "", "Batch": "", "Department": "", "Education": "",
        "Total Fee": 0.0, "Payment Date": "N/A",
    }
    base_defaults = {
        "Domain": "General", "Emergency Phone Number": "", "Remarks": "",
        "Follow-up Status": "Not Contacted", "Number of Installments": 1,
    }
    for column, default in required_base_columns.items():
        if column not in df.columns:
            df[column] = pd.Series(dtype="float64" if isinstance(default, float) else "object")
    for column, default in base_defaults.items():
        if column not in df.columns:
            df[column] = pd.Series(
                dtype="int64" if isinstance(default, int) else "object"
            )
        df[column] = df[column].fillna(default)

    for number in range(1, 4):
        amount_col = f"Installment {number} Amount"
        due_col = f"Installment {number} Due Date"
        paid_col = f"Installment {number} Paid Amount"
        status_col = f"Installment {number} Status"
        if amount_col not in df.columns:
            df[amount_col] = 0
        if due_col not in df.columns:
            df[due_col] = ""
        if paid_col not in df.columns:
            if number == 1 and "Paid Amount" in df.columns:
                df[paid_col] = df["Paid Amount"]
            else:
                df[paid_col] = 0
        if status_col not in df.columns:
            df[status_col] = ""
        df[amount_col] = pd.to_numeric(df[amount_col], errors="coerce").fillna(0).clip(lower=0)
        df[paid_col] = pd.to_numeric(df[paid_col], errors="coerce").fillna(0).clip(lower=0)

    if df.empty:
        derived_defaults = {
            "Paid Amount": 0.0, "Total Paid Amount": 0.0,
            "Pending Amount": 0.0, "Payment Status": "",
            "Next Installment Due Date": "", "Next Installment Amount": 0.0,
            "Overdue Installment Count": 0, "Days Late": 0, "Due Date": "",
            "Risk Score": 0, "Risk Level": "", "Contact Action": "",
        }
        for column, default in derived_defaults.items():
            if column not in df.columns:
                if isinstance(default, float):
                    dtype = "float64"
                elif isinstance(default, int):
                    dtype = "int64"
                else:
                    dtype = "object"
                df[column] = pd.Series(dtype=dtype)
        return df.reset_index(drop=True)

    rows = []
    for _, source in df.iterrows():
        row = source.to_dict()
        count = max(1, min(3, int(pd.to_numeric(row.get("Number of Installments", 1), errors="coerce") or 1)))
        row["Number of Installments"] = count
        total_paid = 0.0
        overdue_count = 0
        overdue_days = []
        unpaid = []
        for number in range(1, 4):
            amount = float(row.get(f"Installment {number} Amount", 0) or 0)
            paid = min(float(row.get(f"Installment {number} Paid Amount", 0) or 0), amount)
            due = as_date(row.get(f"Installment {number} Due Date"))
            active = number <= count
            if not active:
                amount, paid, due, status = 0.0, 0.0, None, ""
            elif paid >= amount and amount > 0:
                status = "Paid"
            elif due and due < today and paid < amount:
                status = "Overdue"
                overdue_count += 1
                overdue_days.append((today - due).days)
            elif paid > 0:
                status = "Partial"
            else:
                status = "Pending"
            row[f"Installment {number} Amount"] = amount
            row[f"Installment {number} Paid Amount"] = paid
            row[f"Installment {number} Due Date"] = due.isoformat() if due else ""
            row[f"Installment {number} Status"] = status
            total_paid += paid
            if active and paid < amount:
                unpaid.append((due or date.max, amount - paid))

        total_fee = float(row.get("Total Fee", 0) or 0)
        row["Paid Amount"] = total_paid
        row["Total Paid Amount"] = total_paid
        row["Pending Amount"] = max(total_fee - total_paid, 0)
        row["Payment Status"] = (
            "Paid" if row["Pending Amount"] <= 0
            else "Pending" if total_paid <= 0 else "Partial"
        )
        unpaid.sort(key=lambda item: item[0])
        row["Next Installment Due Date"] = (
            unpaid[0][0].isoformat() if unpaid and unpaid[0][0] != date.max else ""
        )
        row["Next Installment Amount"] = unpaid[0][1] if unpaid else 0
        row["Overdue Installment Count"] = overdue_count
        row["Days Late"] = max(overdue_days, default=0)
        row["Due Date"] = row["Next Installment Due Date"]
        pending_factor = (row["Pending Amount"] / total_fee) * 60 if total_fee > 0 else 0
        late_factor = (min(row["Days Late"], 90) / 90) * 25
        installment_factor = (min(overdue_count, 3) / 3) * 15
        score = max(0, min(100, round(pending_factor + late_factor + installment_factor)))
        row["Risk Score"] = score
        row["Risk Level"] = "Low Risk" if score <= 30 else "Medium Risk" if score <= 70 else "High Risk"
        row["Contact Action"] = {
            "Low Risk": "Send Reminder",
            "Medium Risk": "Call Student / Parent",
            "High Risk": "Final Warning",
        }[row["Risk Level"]]
        rows.append(row)
    return pd.DataFrame(rows)


@st.cache_data
def get_initial_data():
    """Return an empty, fully typed student dataset.

    Student records are created only through the Add Student form and persisted
    in MongoDB Atlas. No demonstration students are embedded in the source code.
    """
    return calculate_metrics(pd.DataFrame()).reset_index(drop=True)


def installment_rows(student_df, include_paid=True):
    installment_columns = [
        "Student ID", "Student Name", "Domain", "Phone Number",
        "Emergency Phone Number", "Installment Number", "Installment Amount",
        "Installment Paid", "Installment Pending", "Due Date", "Days Overdue",
        "Installment Status", "Risk Level", "Follow-up Status",
    ]
    records = []
    today = date.today()
    for _, student in student_df.iterrows():
        for number in range(1, int(student["Number of Installments"]) + 1):
            amount = float(student[f"Installment {number} Amount"])
            paid = float(student[f"Installment {number} Paid Amount"])
            status = student[f"Installment {number} Status"]
            if not include_paid and status == "Paid":
                continue
            due = as_date(student[f"Installment {number} Due Date"])
            records.append({
                "Student ID": student["Student ID"],
                "Student Name": student["Student Name"],
                "Domain": student["Domain"],
                "Phone Number": student["Phone Number"],
                "Emergency Phone Number": student["Emergency Phone Number"],
                "Installment Number": number,
                "Installment Amount": amount,
                "Installment Paid": paid,
                "Installment Pending": max(amount - paid, 0),
                "Due Date": due.isoformat() if due else "",
                "Days Overdue": max((today - due).days, 0) if due and due < today and paid < amount else 0,
                "Installment Status": status,
                "Risk Level": student["Risk Level"],
                "Follow-up Status": student["Follow-up Status"],
            })
    return pd.DataFrame(records, columns=installment_columns)


def editable_selectbox(label, options, key, current_value=None):
    values = list(dict.fromkeys(str(item).strip() for item in options if str(item).strip()))
    current = str(current_value or "").strip()
    if current and current not in values:
        values.append(current)
    index = values.index(current) if current in values else 0
    return st.selectbox(
        label, values, index=index, key=key, accept_new_options=True,
        placeholder=f"Select or type {label.lower()}",
    )


def validate_installments(total_fee, count, amounts, dates, paid_amounts):
    errors = []
    if count not in (1, 2, 3):
        errors.append("Number of Installments must be between 1 and 3.")
    if any(amount <= 0 for amount in amounts[:count]):
        errors.append("Every active installment amount must be greater than zero.")
    if round(sum(amounts[:count]), 2) != round(float(total_fee), 2):
        errors.append("The sum of installment amounts must equal Total Fee.")
    if any(paid_amounts[i] > amounts[i] for i in range(count)):
        errors.append("An installment paid amount cannot exceed its installment amount.")
    if any(not dates[i] for i in range(count)):
        errors.append("Every active installment must have a due date.")
    for index in range(1, count):
        if dates[index] and dates[index - 1] and dates[index] < dates[index - 1]:
            errors.append(f"Installment {index + 1} Due Date cannot be before Installment {index} Due Date.")
    return errors


def clear_filters():
    for key in FILTER_KEYS:
        st.session_state.pop(key, None)
    st.session_state.ui_reset_version = (
        st.session_state.get("ui_reset_version", 0) + 1
    )


def logout():
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.role = ""
    st.rerun()


def audit_value(value):
    if value is None or (not isinstance(value, (list, dict)) and pd.isna(value)):
        return ""
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value


def audit_snapshot(record):
    if record is None:
        return {}
    return {
        column: audit_value(record.get(column, ""))
        for column in AUDIT_COLUMNS
        if column in record
    }


def record_activity(action, before=None, after=None):
    before_data = audit_snapshot(before)
    after_data = audit_snapshot(after)
    student_id = after_data.get("Student ID") or before_data.get("Student ID", "")
    student_name = after_data.get("Student Name") or before_data.get("Student Name", "")
    changed_fields = []
    if action == "Edit":
        changed_fields = [
            column for column in AUDIT_COLUMNS
            if before_data.get(column, "") != after_data.get(column, "")
        ]
    elif action == "Add":
        changed_fields = ["New student record"]
    elif action == "Delete":
        changed_fields = ["Student record deleted"]
    activity_record = {
        "Timestamp": datetime.now().isoformat(timespec="seconds"),
        "Action": action,
        "Student ID": student_id,
        "Student Name": student_name,
        "Changed By": st.session_state.get("username", ""),
        "Role": st.session_state.get("role", ""),
        "Changed Fields": ", ".join(changed_fields) if changed_fields else "No field changes",
        "Before": json.dumps(before_data, ensure_ascii=False, default=str),
        "After": json.dumps(after_data, ensure_ascii=False, default=str),
    }
    st.session_state.activity_log.append(activity_record)
    success, error = insert_mongodb_record(
        "activity_collection", activity_record
    )
    if not success:
        st.session_state.database_warning = error


def save_email_log(student, installment, recipient_email, subject, result):
    email_record = {
        "Timestamp": datetime.now().isoformat(timespec="seconds"),
        "Student ID": student["Student ID"],
        "Student Name": student["Student Name"],
        "Recipient Email": str(recipient_email or "").strip(),
        "Installment Number": installment["Installment Number"],
        "Subject": subject,
        "Pending Amount": installment["Installment Pending"],
        "Sent By": st.session_state.get("username", ""),
        "Message ID": result.get("message_id", ""),
        "Email Status": "Sent" if result.get("success") else "Failed",
        "Error Message": result.get("error", ""),
    }
    st.session_state.email_log.append(email_record)
    success, error = insert_mongodb_record("email_collection", email_record)
    if not success:
        st.session_state.database_warning = error


def email_subject(student, high_risk=False):
    prefix = "Urgent: " if high_risk else ""
    return f"{prefix}Fee payment reminder - {student['Student Name']}"


def email_reminder_body(student, installment, config, high_risk=False):
    body = (
        f"Hello {student['Student Name']},\n\n"
        f"This is a fee installment reminder from {config['college_name']}.\n\n"
        f"Student ID: {student['Student ID']}\n"
        f"Installment: {int(installment['Installment Number'])}\n"
        f"Installment Amount: ₹{installment['Installment Amount']:,.0f}\n"
        f"Paid Amount: ₹{installment['Installment Paid']:,.0f}\n"
        f"Pending Amount: ₹{installment['Installment Pending']:,.0f}\n"
        f"Total Pending Fee: ₹{student['Pending Amount']:,.0f}\n"
        f"Due Date: {installment['Due Date']}\n"
        f"Days Overdue: {int(installment['Days Overdue'])}\n"
    )
    if high_risk:
        body += (
            f"Risk Level: {student['Risk Level']}\n"
            f"Recommended Action: {student['Contact Action']}\n"
        )
    return (
        body
        + "\nPlease complete the payment as soon as possible or contact the accounts "
        "department if you need assistance.\n\nThank you,\n"
        + config["college_name"]
    )


def earliest_unpaid_installment(student):
    unpaid = installment_rows(pd.DataFrame([student]), include_paid=False)
    if unpaid.empty:
        return None
    unpaid["_due_sort"] = pd.to_datetime(
        unpaid["Due Date"], errors="coerce"
    ).fillna(pd.Timestamp.max)
    return unpaid.sort_values(["_due_sort", "Installment Number"]).iloc[0]


def due_or_overdue_installment(student):
    installment = earliest_unpaid_installment(student)
    if installment is None:
        return None
    due_date = as_date(installment["Due Date"])
    if due_date is None or due_date > date.today():
        return None
    return installment


def bulk_email_panel(student_df):
    st.subheader("📧 Email Students Whose Fees Are Due")
    st.caption(
        "One Admin confirmation and one click sends a separate Gmail reminder to every "
        "student whose earliest unpaid installment is due today or overdue. Students with "
        "only future installments are excluded automatically."
    )
    candidates = student_df[
        pd.to_numeric(student_df["Pending Amount"], errors="coerce").fillna(0) > 0
    ].copy()
    if candidates.empty:
        st.success("Every student is fully paid. No reminder is needed.")
        return

    reminder_rows = []
    for _, student in candidates.iterrows():
        installment = due_or_overdue_installment(student)
        if installment is None:
            continue
        config = gmail_config()
        reminder_rows.append({
            "Student ID": student["Student ID"],
            "Student Name": student["Student Name"],
            "Email": student["Email"],
            "Total Pending Fee": student["Pending Amount"],
            "Installment Number": int(installment["Installment Number"]),
            "Installment Status": installment["Installment Status"],
            "Installment Pending Amount": installment["Installment Pending"],
            "Due Date": installment["Due Date"],
            "Days Overdue": installment["Days Overdue"],
            "Risk Level": student["Risk Level"],
            "Email Valid": "Yes" if valid_email_address(student["Email"]) else "No",
            "Subject": email_subject(student),
            "Reminder Message": email_reminder_body(student, installment, config),
        })

    preview = pd.DataFrame(reminder_rows)
    if preview.empty:
        st.info("No installments are due today or overdue. No reminder is needed.")
        return

    valid_count = int((preview["Email Valid"] == "Yes").sum())
    invalid_count = len(preview) - valid_count
    future_count = len(candidates) - len(preview)
    p1, p2, p3, p4 = st.columns(4)
    p1.metric("Due / Overdue Students", len(preview))
    p2.metric("Valid Email Addresses", valid_count)
    p3.metric("Invalid Email Addresses", invalid_count)
    p4.metric("Future Due — Excluded", future_count)
    st.dataframe(preview, width="stretch", hide_index=True)
    if invalid_count:
        st.warning(
            f"{invalid_count} student(s) have invalid email addresses. Their attempts will "
            "be recorded as Failed."
        )
    st.download_button(
        f"📥 Download All {len(preview)} Email Reminders",
        data=preview.to_csv(index=False).encode("utf-8-sig"),
        file_name="all_pending_fee_email_reminders.csv",
        mime="text/csv",
        key="download_all_pending_reminders",
        width="stretch",
    )
    config = gmail_config()
    st.markdown("#### Automatic Gmail sending")
    confirmed = st.checkbox(
        f"I confirm sending an email reminder to all {len(preview)} due/overdue students.",
        key="automatic_bulk_email_confirm",
    )
    automatic_disabled = (
        st.session_state.role != "Admin" or not config["ready"] or not confirmed
    )
    send_automatic = st.button(
        f"📧 Send Gmail Reminder to All {len(preview)} Due/Overdue Students",
        key="automatic_bulk_email_send",
        disabled=automatic_disabled,
        type="primary",
        width="stretch",
        help="Sends one private email to each pending-fee student's email address.",
    )
    if st.session_state.role != "Admin":
        st.warning("Only an Admin can send bulk email reminders.")
    elif not config["ready"]:
        st.caption(
            "Gmail sending is disabled until these settings are configured: "
            + ", ".join(config["missing_keys"])
        )
    if send_automatic:
        progress = st.progress(0, text="Starting Gmail reminders…")
        results = []
        total = len(preview)
        for position, preview_row in preview.reset_index(drop=True).iterrows():
            student = candidates[
                candidates["Student ID"].astype(str)
                == str(preview_row["Student ID"])
            ].iloc[0]
            installment = due_or_overdue_installment(student)
            subject = email_subject(student)
            body = email_reminder_body(student, installment, config)
            result = send_gmail_message(student["Email"], subject, body)
            save_email_log(student, installment, student["Email"], subject, result)
            results.append({
                "Student ID": student["Student ID"],
                "Student Name": student["Student Name"],
                "Recipient Email": student["Email"],
                "Email Status": "Sent" if result["success"] else "Failed",
                "Message ID": result["message_id"],
                "Error Message": result["error"],
            })
            progress.progress(
                (position + 1) / total,
                text=f"Processed {position + 1} of {total} students…",
            )
        progress.empty()
        results_df = pd.DataFrame(results)
        sent = int((results_df["Email Status"] == "Sent").sum())
        failed = len(results_df) - sent
        if sent:
            st.success(f"{sent} email reminder(s) were accepted by Gmail for sending.")
        if failed:
            st.error(f"{failed} email reminder(s) failed. Review the results and history.")
        st.dataframe(results_df, width="stretch", hide_index=True)
    st.info(
        "Gmail has daily sending limits and anti-spam rules. Use a Google App Password, "
        "send only legitimate college reminders, and avoid repeated bulk sends."
    )


def email_panel(student_df, key_prefix, high_risk_only=False):
    config = gmail_config()
    candidates = student_df.copy()
    if high_risk_only:
        candidates = candidates[candidates["Risk Level"] == "High Risk"]
    candidates = candidates[candidates["Payment Status"] != "Paid"]
    if candidates.empty:
        st.info("No eligible students are available for this reminder.")
        return
    options = (
        candidates["Student ID"].astype(str) + " - " + candidates["Student Name"].astype(str)
    ).tolist()
    selected = st.selectbox("Select Student", options, key=f"{key_prefix}_student")
    student_id = selected.split(" - ", 1)[0]
    student = candidates[candidates["Student ID"].astype(str) == student_id].iloc[0]
    unpaid = installment_rows(pd.DataFrame([student]), include_paid=False)
    if high_risk_only:
        unpaid = unpaid[unpaid["Installment Status"] == "Overdue"]
    if unpaid.empty:
        st.info("This student has no eligible unpaid installment.")
        return
    installment_labels = [
        f"Installment {int(row['Installment Number'])} — {row['Installment Status']} — ₹{row['Installment Pending']:,.0f}"
        for _, row in unpaid.iterrows()
    ]
    selected_installment = st.selectbox(
        "Select Installment", installment_labels, key=f"{key_prefix}_installment"
    )
    installment_number = int(selected_installment.split()[1])
    installment = unpaid[unpaid["Installment Number"] == installment_number].iloc[0]
    recipient_email = student["Email"]
    st.write(f"Recipient email: `{recipient_email or 'Not available'}`")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Installment Amount", f"₹{installment['Installment Amount']:,.0f}")
    c2.metric("Paid", f"₹{installment['Installment Paid']:,.0f}")
    c3.metric("Pending", f"₹{installment['Installment Pending']:,.0f}")
    c4.metric("Days Overdue", int(installment["Days Overdue"]))
    st.caption(
        f"Due: {installment['Due Date']} · Risk: {student['Risk Level']} · "
        f"Recommended action: {student['Contact Action']}"
    )
    subject = email_subject(student, high_risk=high_risk_only)
    preview_text = email_reminder_body(
        student, installment, config, high_risk=high_risk_only
    )
    st.text_input("Email Subject", value=subject, disabled=True, key=f"{key_prefix}_subject")
    st.text_area(
        "Email Preview",
        preview_text,
        height=250,
        key=f"{key_prefix}_preview",
    )
    is_admin = st.session_state.role == "Admin"
    if not is_admin:
        st.info("Only an Admin can send email reminders.")
        return
    confirmed = st.checkbox(
        "I confirm that I want to send this email reminder.",
        key=f"{key_prefix}_confirm",
    )
    disabled = (
        not confirmed or not config["ready"] or
        not valid_email_address(recipient_email) or
        installment["Installment Status"] == "Paid"
    )
    if not config["ready"]:
        st.warning(
            "Gmail sending is disabled. Configure these values in "
            "`.streamlit/secrets.toml`: "
            + ", ".join(config["missing_keys"])
        )
        with st.expander("Gmail setup help"):
            st.code(
                'GMAIL_SENDER_EMAIL = "your_gmail@gmail.com"\n'
                'GMAIL_APP_PASSWORD = "your_16_character_app_password"\n'
                'GMAIL_SMTP_HOST = "smtp.gmail.com"\n'
                'GMAIL_SMTP_PORT = 465\n'
                'COLLEGE_NAME = "Your College Name"',
                language="toml",
            )
            st.caption(
                "Enable Google 2-Step Verification, create an App Password, save the "
                "file, and restart Streamlit. Never use or expose the normal Gmail password."
            )
    if st.button("📧 Send Gmail Reminder", key=f"{key_prefix}_send", disabled=disabled):
        with st.spinner("Sending email reminder…"):
            result = send_gmail_message(recipient_email, subject, preview_text)
        save_email_log(student, installment, recipient_email, subject, result)
        if result["success"]:
            st.success(f"Email accepted by Gmail. Message ID: {result['message_id']}")
        else:
            st.error(result["error"])


if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""
if "role" not in st.session_state:
    st.session_state.role = ""
if "ui_reset_version" not in st.session_state:
    st.session_state.ui_reset_version = 0

st.markdown(professional_css(), unsafe_allow_html=True)
sidebar_brand()

if not st.session_state.logged_in:
    brand_hero(
        "A professional workspace for installment tracking, fee collection, "
        "risk analysis, student management, and timely follow-up."
    )
    left, center, right = st.columns([1, 1.15, 1])
    with center:
        st.subheader("🔐 Login")
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            login = st.form_submit_button("Login", width="stretch")
        if login:
            account = DEMO_USERS.get(username.strip())
            if account and account["password"] == password:
                st.session_state.logged_in = True
                st.session_state.username = username.strip()
                st.session_state.role = account["role"]
                st.rerun()
            else:
                st.error("Incorrect username or password.")
        st.caption("Demo Admin: admin / admin123")
    st.stop()

if "email_log" not in st.session_state:
    email_records, email_error = load_mongodb_records(
        "email_collection", "Timestamp"
    )
    st.session_state.email_log = email_records
    if email_error:
        st.session_state.database_warning = email_error
if "activity_log" not in st.session_state:
    activity_records, activity_error = load_mongodb_records(
        "activity_collection", "Timestamp"
    )
    st.session_state.activity_log = activity_records
    if activity_error:
        st.session_state.database_warning = activity_error

if "df" not in st.session_state:
    student_records, student_error = load_mongodb_records(
        "students_collection", "Student ID"
    )
    if student_records:
        st.session_state.df = calculate_metrics(
            pd.DataFrame(student_records)
        ).reset_index(drop=True)
        st.session_state.database_connected = True
    elif not student_error:
        # A connected but empty Atlas collection is intentional. Keep the
        # dashboard empty instead of restoring demonstration sample records.
        st.session_state.df = get_initial_data().iloc[0:0].copy()
        st.session_state.database_connected = True
    else:
        st.session_state.df = get_initial_data().copy()
        persisted = persist_session_students()
        if student_error and not persisted:
            st.session_state.database_warning = student_error
else:
    if "Course" in st.session_state.df.columns and "Education" not in st.session_state.df.columns:
        st.session_state.df = st.session_state.df.rename(columns={"Course": "Education"})
    st.session_state.df = calculate_metrics(st.session_state.df.copy()).reset_index(drop=True)

with st.sidebar:
    st.markdown("### 👤 Signed in")
    st.write(f"**Username:** {st.session_state.username}")
    st.write(f"**Role:** {st.session_state.role}")
    if st.button("🚪 Logout", key="sidebar_logout", width="stretch"):
        logout()

    if st.session_state.role == "Admin":
        database, database_error = mongodb_database()
        st.markdown("---")
        st.markdown("### 🗄️ Database Status")
        if database is not None:
            st.success("MongoDB Atlas: Connected")
            st.caption(f"Database: `{mongodb_config()['database']}`")
        else:
            st.error("MongoDB Atlas: Disconnected")
            st.caption(database_error)

        config = gmail_config()
        st.markdown("---")
        st.markdown("### ✉️ Gmail Status")
        st.write(
            f"Sender Email: "
            f"{'Configured' if secret_is_configured(config['sender_email']) else 'Missing'}"
        )
        st.write(
            f"App Password: "
            f"{'Configured' if secret_is_configured(config['app_password']) else 'Missing'}"
        )
        st.write(f"SMTP Host: `{config['smtp_host']}`")
        st.write(f"SMTP Port: `{config['smtp_port']}`")
        st.write(f"Gmail Configuration Ready: {'Yes' if config['ready'] else 'No'}")
        if config["missing_keys"]:
            st.caption("Missing: " + ", ".join(config["missing_keys"]))

source_df = st.session_state.df.copy().reset_index(drop=True)

if st.session_state.get("database_warning"):
    st.warning(st.session_state.database_warning)

with st.sidebar:
    st.markdown("---")
    st.markdown("### 🔎 Filters & Search")
    st.caption("Empty selections show all records.")
    batch_filter = st.multiselect(
        "Batch", sorted(source_df["Batch"].astype(str).unique()), key="batch_filter"
    )
    department_filter = st.multiselect(
        "Department", sorted(source_df["Department"].astype(str).unique()),
        key="department_filter",
    )
    education_filter = st.multiselect(
        "Education",
        sorted(source_df["Education"].astype(str).unique()),
        key="education_filter",
    )
    domain_filter = st.multiselect(
        "Domain", sorted(source_df["Domain"].astype(str).unique()), key="domain_filter"
    )
    status_filter = st.multiselect(
        "Payment Status", sorted(source_df["Payment Status"].astype(str).unique()),
        key="status_filter",
    )
    risk_filter = st.multiselect(
        "Risk Level", sorted(source_df["Risk Level"].astype(str).unique()), key="risk_filter"
    )
    installment_status_filter = st.multiselect(
        "Installment Status", ["Paid", "Partial", "Pending", "Overdue"],
        key="installment_status_filter",
    )
    search_query = st.text_input(
        "Search ID, name, batch, department, education, domain, or phone",
        key="search_query",
    )
    st.button(
        "🔄 Reset All Filters",
        key="reset_all_filters",
        width="stretch",
        on_click=clear_filters,
        help="Clears sidebar, installment-defaulter, and activity-history filters.",
    )

filtered_df = source_df.copy()
for values, column in [
    (batch_filter, "Batch"), (department_filter, "Department"),
    (education_filter, "Education"), (domain_filter, "Domain"),
    (status_filter, "Payment Status"), (risk_filter, "Risk Level"),
]:
    if values:
        filtered_df = filtered_df[filtered_df[column].astype(str).isin(values)]
if installment_status_filter:
    matching_ids = installment_rows(source_df)
    matching_ids = matching_ids[
        matching_ids["Installment Status"].isin(installment_status_filter)
    ]["Student ID"].unique()
    filtered_df = filtered_df[filtered_df["Student ID"].isin(matching_ids)]
if search_query.strip():
    query = search_query.strip()
    mask = pd.Series(False, index=filtered_df.index)
    for column in [
        "Student ID", "Student Name", "Batch", "Department", "Education", "Domain",
        "Phone Number", "Emergency Phone Number",
    ]:
        mask |= filtered_df[column].astype(str).str.contains(query, case=False, na=False)
    filtered_df = filtered_df[mask]
filtered_df = filtered_df.reset_index(drop=True)

if "flash_message" in st.session_state:
    st.success(st.session_state.pop("flash_message"))

account_col, logout_col = st.columns([6, 1])
with account_col:
    st.markdown(
        f"**Signed in:** {st.session_state.username} · **Role:** {st.session_state.role}"
    )
with logout_col:
    if st.button("🚪 Logout", key="main_logout", width="stretch"):
        logout()

brand_hero(
    "Installment analytics, risk scoring, follow-up, and reporting from one "
    "live student finance workspace.",
    f"Signed in as {st.session_state.username} ({st.session_state.role})",
)

tabs = st.tabs([
    "📊 Dashboard", "📋 Defaulters", "⚠️ Risk Analysis", "👤 Student Details",
    "✏️ Manage Students", "📥 Reports", "🕘 Activity History",
])
ui_reset_version = st.session_state.ui_reset_version

with tabs[0]:
    if filtered_df.empty:
        st.warning("No records match the current search or filters.")
    installments = installment_rows(filtered_df) if not filtered_df.empty else pd.DataFrame()
    if not installments.empty:
        due_dates = pd.to_datetime(installments["Due Date"], errors="coerce").dt.date
        due_soon = installments[
            installments["Installment Status"].isin(["Pending", "Partial"])
            & due_dates.between(date.today(), date.today() + timedelta(days=7))
        ]
        overdue = installments[installments["Installment Status"] == "Overdue"]
        followup_students = overdue["Student ID"].nunique()
    else:
        due_soon = overdue = pd.DataFrame()
        followup_students = 0
    n1, n2, n3, n4 = st.columns(4)
    notices = [
        (n1, "notice-blue", "Due in next 7 days", len(due_soon)),
        (n2, "notice-red", "Overdue installments", len(overdue)),
        (n3, "notice-orange", "Overdue amount", f"₹{overdue.get('Installment Pending', pd.Series(dtype=float)).sum():,.0f}"),
        (n4, "notice-green", "Email follow-up", followup_students),
    ]
    for column, css_class, title, value in notices:
        column.markdown(
            f'<div class="notice {css_class}"><div class="metric-title">{title}</div>'
            f'<div class="metric-value">{value}</div></div>', unsafe_allow_html=True
        )
    total_fee = filtered_df["Total Fee"].sum()
    total_paid = filtered_df["Total Paid Amount"].sum()
    total_pending = filtered_df["Pending Amount"].sum()
    k1, k2, k3, k4 = st.columns(4)
    for column, title, value in [
        (k1, "Students", len(filtered_df)), (k2, "Total Fees", f"₹{total_fee:,.0f}"),
        (k3, "Collected", f"₹{total_paid:,.0f}"), (k4, "Pending", f"₹{total_pending:,.0f}"),
    ]:
        column.markdown(
            f'<div class="card"><div class="metric-title">{title}</div>'
            f'<div class="metric-value">{value}</div></div>', unsafe_allow_html=True
        )
    if not filtered_df.empty:
        c1, c2 = st.columns(2)
        status_counts = filtered_df["Payment Status"].value_counts().reset_index()
        status_counts.columns = ["Payment Status", "Students"]
        c1.plotly_chart(
            px.pie(status_counts, names="Payment Status", values="Students",
                   title="Payment Status Distribution", hole=0.45),
            width="stretch",
        )
        batch_counts = filtered_df[filtered_df["Payment Status"] != "Paid"].groupby(
            "Batch"
        ).size().reset_index(name="Defaulters")
        if not batch_counts.empty:
            c2.plotly_chart(
                px.bar(batch_counts, x="Batch", y="Defaulters",
                       title="Batch-wise Defaulters", color="Defaulters"),
                width="stretch",
            )
        else:
            c2.info("No batch defaulters to chart.")
        analysis_view = st.radio(
            "Analysis View", ["Education-wise Pending", "Domain-wise Pending"],
            horizontal=True,
        )
        group_column = "Education" if analysis_view == "Education-wise Pending" else "Domain"
        summary = filtered_df.groupby(group_column, dropna=False)["Pending Amount"].sum()
        summary = summary.sort_values(ascending=False).head(10).reset_index()
        summary = summary[summary["Pending Amount"] > 0]
        if not summary.empty:
            chart_title = (
                "Top 10 Education Programs by Pending Amount"
                if group_column == "Education"
                else "Top 10 Domains by Pending Amount"
            )
            figure = px.bar(
                summary, x="Pending Amount", y=group_column, orientation="h",
                title=chart_title, color="Pending Amount",
            )
            figure.update_layout(yaxis={"categoryorder": "total ascending"})
            figure.update_xaxes(tickprefix="₹", tickformat=",.0f")
            st.plotly_chart(figure, width="stretch")
        else:
            st.info(f"No {group_column.lower()} pending data to chart.")

with tabs[1]:
    st.subheader("📋 Defaulter Table")
    defaulters = filtered_df[filtered_df["Payment Status"] != "Paid"]
    defaulter_columns = [
        "Student ID", "Student Name", "Batch", "Department", "Education", "Domain",
        "Phone Number", "Emergency Phone Number", "Pending Amount", "Days Late",
        "Overdue Installment Count", "Payment Status", "Risk Score", "Risk Level",
        "Contact Action", "Follow-up Status",
    ]
    if defaulters.empty:
        st.info("No defaulters match the current filters.")
    else:
        st.dataframe(defaulters[defaulter_columns], width="stretch", hide_index=True)

    st.subheader("📅 Installment Defaulters")
    inst_defaulters = installment_rows(filtered_df, include_paid=False)
    if inst_defaulters.empty:
        st.info("No installment defaulters match the current filters.")
    else:
        f1, f2, f3, f4 = st.columns(4)
        inst_status = f1.multiselect(
            "Installment Status", ["Pending", "Partial", "Overdue"], key="table_inst_status"
        )
        inst_domains = f2.multiselect(
            "Domain", sorted(inst_defaulters["Domain"].unique()), key="table_inst_domain"
        )
        inst_risks = f3.multiselect(
            "Risk Level", sorted(inst_defaulters["Risk Level"].unique()), key="table_inst_risk"
        )
        valid_due_dates = pd.to_datetime(inst_defaulters["Due Date"], errors="coerce").dropna()
        min_due = valid_due_dates.min().date() if not valid_due_dates.empty else date.today()
        max_due = valid_due_dates.max().date() if not valid_due_dates.empty else date.today()
        due_range = f4.date_input(
            "Due Date Range", value=(min_due, max_due), key="table_inst_due"
        )
        shown = inst_defaulters.copy()
        if inst_status:
            shown = shown[shown["Installment Status"].isin(inst_status)]
        if inst_domains:
            shown = shown[shown["Domain"].isin(inst_domains)]
        if inst_risks:
            shown = shown[shown["Risk Level"].isin(inst_risks)]
        if isinstance(due_range, (tuple, list)) and len(due_range) == 2:
            parsed_due = pd.to_datetime(shown["Due Date"], errors="coerce").dt.date
            shown = shown[parsed_due.between(due_range[0], due_range[1])]
        if shown.empty:
            st.info("No installment defaulters match the current filters.")
        else:
            st.dataframe(shown, width="stretch", hide_index=True)

    st.markdown("---")
    bulk_email_panel(source_df)
    if st.session_state.role == "Admin":
        st.subheader("📧 Email Reminder History")
        history = pd.DataFrame(st.session_state.email_log)
        if history.empty:
            st.info("No email reminder attempts have been recorded.")
        else:
            st.dataframe(history, width="stretch", hide_index=True)
            st.download_button(
                "Download Email History CSV", history.to_csv(index=False).encode("utf-8"),
                "email_reminder_history.csv", "text/csv",
            )

with tabs[2]:
    st.subheader("⚠️ Risk Analysis")
    risk_df = filtered_df[filtered_df["Payment Status"] != "Paid"].copy()
    if risk_df.empty:
        st.info("No risk records match the current filters.")
    else:
        figure = px.scatter(
            risk_df, x="Days Late", y="Pending Amount", size="Risk Score",
            color="Risk Level", hover_name="Student Name",
            hover_data=["Domain", "Education"],
            title="Risk Mapping: Days Late vs Pending Amount",
            color_discrete_map={"Low Risk": "#16a34a", "Medium Risk": "#f59e0b", "High Risk": "#dc2626"},
        )
        figure.update_yaxes(tickprefix="₹", tickformat=",.0f")
        st.plotly_chart(figure, width="stretch")
        st.dataframe(
            risk_df[[
                "Student ID", "Student Name", "Domain", "Phone Number",
                "Emergency Phone Number", "Pending Amount", "Days Late",
                "Overdue Installment Count", "Risk Score", "Risk Level", "Contact Action",
            ]],
            width="stretch", hide_index=True,
        )
    st.subheader("📥 Download Risky Student Data")
    if risk_df.empty:
        st.info("No risky student data is available for download.")
    else:
        high_risk_download = risk_df[risk_df["Risk Level"] == "High Risk"].copy()
        download_col1, download_col2 = st.columns(2)
        download_col1.download_button(
            f"Download All Risk Records ({len(risk_df)})",
            data=risk_df.to_csv(index=False).encode("utf-8-sig"),
            file_name="all_risk_students.csv",
            mime="text/csv",
            key="download_all_risk_students",
            width="stretch",
        )
        download_col2.download_button(
            f"Download High-Risk Students ({len(high_risk_download)})",
            data=high_risk_download.to_csv(index=False).encode("utf-8-sig"),
            file_name="high_risk_students.csv",
            mime="text/csv",
            key="download_high_risk_students",
            width="stretch",
            disabled=high_risk_download.empty,
        )
        st.caption(
            "Downloads use the latest student data and respect the active sidebar filters."
        )

with tabs[3]:
    st.subheader("👤 Student Detail View")
    detail_options = (
        source_df["Student ID"].astype(str) + " - " + source_df["Student Name"].astype(str)
    ).tolist()
    selected_detail = st.selectbox(
        "Select Student",
        detail_options,
        index=None,
        placeholder="Choose a student to view details",
        key=f"detail_student_{ui_reset_version}",
    )
    if selected_detail:
        detail_id = selected_detail.split(" - ", 1)[0]
        student = source_df[source_df["Student ID"].astype(str) == detail_id].iloc[0]
        c1, c2, c3 = st.columns(3)
        c1.markdown(
            f"""<div class="card"><h4>Personal</h4>
            <p><b>Student ID:</b> {student['Student ID']}</p>
            <p><b>Name:</b> {student['Student Name']}</p>
            <p><b>Student Phone Number:</b> {student['Phone Number']}</p>
            <p><b>Emergency Phone Number:</b> {student['Emergency Phone Number']}</p>
            <p><b>Email:</b> {student['Email']}</p></div>""", unsafe_allow_html=True
        )
        c2.markdown(
            f"""<div class="card"><h4>Academic</h4>
            <p><b>Batch:</b> {student['Batch']}</p>
            <p><b>Department:</b> {student['Department']}</p>
            <p><b>Education:</b> {student['Education']}</p>
            <p><b>Domain:</b> {student['Domain']}</p>
            <p><b>Remarks:</b> {student['Remarks']}</p></div>""", unsafe_allow_html=True
        )
        c3.markdown(
            f"""<div class="card"><h4>Financial</h4>
            <p><b>Total Fee:</b> ₹{student['Total Fee']:,.0f}</p>
            <p><b>Total Paid:</b> ₹{student['Total Paid Amount']:,.0f}</p>
            <p><b>Pending:</b> ₹{student['Pending Amount']:,.0f}</p>
            <p><b>Payment Status:</b> {student['Payment Status']}</p>
            <p><b>Risk:</b> {student['Risk Level']} ({student['Risk Score']})</p></div>""",
            unsafe_allow_html=True,
        )
        st.subheader("💳 Installment Details")
        details = installment_rows(pd.DataFrame([student]))
        details = details.rename(columns={
            "Installment Paid": "Paid Amount", "Installment Pending": "Remaining Amount",
        })[[
            "Installment Number", "Installment Amount", "Due Date", "Paid Amount",
            "Remaining Amount", "Installment Status",
        ]]
        st.dataframe(
            details.style.map(
                lambda value: (
                    "background-color:#16a34a;color:white" if value == "Paid"
                    else "background-color:#f59e0b;color:white" if value == "Partial"
                    else "background-color:#2563eb;color:white" if value == "Pending"
                    else "background-color:#dc2626;color:white" if value == "Overdue" else ""
                )
            ),
            width="stretch", hide_index=True,
        )
        i1, i2, i3, i4 = st.columns(4)
        i1.metric("Number of Installments", int(student["Number of Installments"]))
        i2.metric("Next Due Date", student["Next Installment Due Date"] or "None")
        i3.metric("Next Amount", f"₹{student['Next Installment Amount']:,.0f}")
        i4.metric("Overdue Count", int(student["Overdue Installment Count"]))

with tabs[4]:
    if st.session_state.role != "Admin":
        st.info("Student record management is restricted to Admin users.")
    else:
        operation = st.radio(
            "Choose Operation", ["➕ Add New Student", "✏️ Edit Student Record", "🗑️ Delete Student"],
            horizontal=True,
            key=f"record_operation_{ui_reset_version}",
        )
        if operation == "➕ Add New Student":
            st.subheader("➕ Add New Student")
            add_count = int(st.selectbox(
                "Number of Installments", [1, 2, 3],
                key=f"add_installment_count_{ui_reset_version}"
            ))
            with st.form(f"add_student_form_{ui_reset_version}"):
                c1, c2, c3 = st.columns(3)
                new_id = c1.text_input(
                    "Student ID*", key=f"add_student_id_{ui_reset_version}"
                )
                new_name = c1.text_input(
                    "Full Name*", key=f"add_student_name_{ui_reset_version}"
                )
                new_gender = c1.selectbox(
                    "Gender", ["Male", "Female", "Other"],
                    key=f"add_gender_{ui_reset_version}",
                )
                new_email = c1.text_input(
                    "Email", key=f"add_email_{ui_reset_version}"
                )
                new_department = editable_selectbox(
                    "Department", DEPARTMENT_OPTIONS,
                    f"add_department_{ui_reset_version}",
                )
                new_batch = editable_selectbox(
                    "Batch", BATCH_OPTIONS, f"add_batch_{ui_reset_version}"
                )
                new_education = editable_selectbox(
                    "Education", EDUCATION_OPTIONS,
                    f"add_education_{ui_reset_version}"
                )
                new_domain = editable_selectbox(
                    "Domain", DOMAIN_OPTIONS, f"add_domain_{ui_reset_version}"
                )
                new_phone = c3.text_input(
                    "Phone Number*", key=f"add_phone_{ui_reset_version}"
                )
                new_emergency = c3.text_input(
                    "Emergency Phone Number (optional)",
                    key=f"add_emergency_{ui_reset_version}",
                )
                same_phone_confirm = c3.checkbox(
                    "I confirm the emergency number may be the same as the student number.",
                    key=f"add_same_phone_{ui_reset_version}",
                )
                new_total = c3.number_input(
                    "Total Fee*", min_value=0.0, step=1000.0,
                    key=f"add_total_fee_{ui_reset_version}",
                )
                new_follow = c3.selectbox(
                    "Follow-up Status", FOLLOW_UP_OPTIONS,
                    key=f"add_follow_up_{ui_reset_version}",
                )
                new_remarks = c3.text_area(
                    "Remarks", key=f"add_remarks_{ui_reset_version}"
                )
                amounts, dates, paid_amounts = [], [], []
                st.markdown("#### Installments")
                columns = st.columns(add_count)
                for number in range(1, add_count + 1):
                    with columns[number - 1]:
                        st.markdown(f"**Installment {number}**")
                        amounts.append(st.number_input(
                            "Amount", min_value=0.0, step=1000.0,
                            key=f"add_i{number}_amount_{ui_reset_version}"
                        ))
                        dates.append(st.date_input(
                            "Due Date", key=f"add_i{number}_due_{ui_reset_version}"
                        ))
                        paid_amounts.append(st.number_input(
                            "Paid Amount", min_value=0.0, step=1000.0,
                            key=f"add_i{number}_paid_{ui_reset_version}"
                        ))
                add_submit = st.form_submit_button("➕ Add Student")
            if add_submit:
                errors = validate_installments(
                    new_total, add_count, amounts, dates, paid_amounts
                )
                phone_digits, emergency_digits = clean_digits(new_phone), clean_digits(new_emergency)
                if not new_id.strip() or not new_name.strip() or new_total <= 0:
                    errors.append("Student ID, Full Name, and Total Fee are required.")
                if new_id.strip() in source_df["Student ID"].astype(str).values:
                    errors.append("Student ID already exists.")
                if not valid_local_phone(new_phone):
                    errors.append("Phone Number must contain exactly 10 digits.")
                if not valid_local_phone(new_emergency, optional=True):
                    errors.append("Emergency Phone Number must be empty or contain exactly 10 digits.")
                if emergency_digits and emergency_digits == phone_digits and not same_phone_confirm:
                    errors.append("Confirm before using the same student and emergency phone number.")
                if new_email and "@" not in new_email:
                    errors.append("Email address is invalid.")
                if errors:
                    for error in dict.fromkeys(errors):
                        st.error(error)
                else:
                    row = {
                        "Student ID": new_id.strip(), "Student Name": new_name.strip(),
                        "Gender": new_gender, "Email": new_email.strip(),
                        "Department": new_department, "Batch": new_batch,
                        "Education": new_education, "Domain": new_domain,
                        "Phone Number": phone_digits,
                        "Emergency Phone Number": emergency_digits,
                        "Total Fee": new_total, "Number of Installments": add_count,
                        "Follow-up Status": new_follow, "Remarks": new_remarks.strip(),
                        "Payment Date": "N/A",
                    }
                    for number in range(1, 4):
                        active = number <= add_count
                        row[f"Installment {number} Amount"] = amounts[number - 1] if active else 0
                        row[f"Installment {number} Due Date"] = (
                            dates[number - 1].isoformat() if active else ""
                        )
                        row[f"Installment {number} Paid Amount"] = (
                            paid_amounts[number - 1] if active else 0
                        )
                    updated = pd.concat([source_df, pd.DataFrame([row])], ignore_index=True)
                    st.session_state.df = calculate_metrics(updated).reset_index(drop=True)
                    persist_session_students()
                    created_record = st.session_state.df[
                        st.session_state.df["Student ID"].astype(str) == new_id.strip()
                    ].iloc[0].to_dict()
                    record_activity("Add", after=created_record)
                    clear_filters()
                    st.session_state.flash_message = f"Student {new_name.strip()} added successfully."
                    st.rerun()

        elif operation == "✏️ Edit Student Record" and not source_df.empty:
            st.subheader("✏️ Edit Student Record")
            edit_options = (
                source_df["Student ID"].astype(str) + " - " + source_df["Student Name"].astype(str)
            ).tolist()
            selected_edit = st.selectbox(
                "Select Student",
                edit_options,
                key=f"edit_student_{ui_reset_version}",
            )
            edit_id = selected_edit.split(" - ", 1)[0]
            original = source_df[source_df["Student ID"].astype(str) == edit_id].iloc[0]
            edit_count = int(st.selectbox(
                "Number of Installments", [1, 2, 3],
                index=int(original["Number of Installments"]) - 1,
                key=f"edit_count_{edit_id}_{ui_reset_version}",
            ))
            with st.form(f"edit_form_{edit_id}_{ui_reset_version}"):
                c1, c2, c3 = st.columns(3)
                edit_name = c1.text_input("Full Name*", value=str(original["Student Name"]))
                edit_gender = c1.selectbox(
                    "Gender", ["Male", "Female", "Other"],
                    index=["Male", "Female", "Other"].index(original["Gender"])
                    if original["Gender"] in ["Male", "Female", "Other"] else 0,
                )
                edit_email = c1.text_input("Email", value=str(original["Email"]))
                edit_department = editable_selectbox(
                    "Department", DEPARTMENT_OPTIONS,
                    f"edit_department_{edit_id}_{ui_reset_version}",
                    original["Department"],
                )
                edit_batch = editable_selectbox(
                    "Batch", BATCH_OPTIONS,
                    f"edit_batch_{edit_id}_{ui_reset_version}", original["Batch"]
                )
                edit_education = editable_selectbox(
                    "Education", EDUCATION_OPTIONS,
                    f"edit_education_{edit_id}_{ui_reset_version}",
                    original["Education"]
                )
                edit_domain = editable_selectbox(
                    "Domain", DOMAIN_OPTIONS,
                    f"edit_domain_{edit_id}_{ui_reset_version}", original["Domain"]
                )
                edit_phone = c3.text_input("Phone Number*", value=str(original["Phone Number"]))
                edit_emergency = c3.text_input(
                    "Emergency Phone Number", value=str(original["Emergency Phone Number"])
                )
                same_phone_confirm = c3.checkbox(
                    "I confirm the emergency number may be the same as the student number."
                )
                edit_total = c3.number_input(
                    "Total Fee*", min_value=0.0, value=float(original["Total Fee"]), step=1000.0
                )
                edit_follow = c3.selectbox(
                    "Follow-up Status", FOLLOW_UP_OPTIONS,
                    index=FOLLOW_UP_OPTIONS.index(original["Follow-up Status"])
                    if original["Follow-up Status"] in FOLLOW_UP_OPTIONS else 0,
                )
                edit_remarks = c3.text_area("Remarks", value=str(original["Remarks"]))
                amounts, dates, paid_amounts = [], [], []
                st.markdown("#### Installments")
                columns = st.columns(edit_count)
                for number in range(1, edit_count + 1):
                    with columns[number - 1]:
                        st.markdown(f"**Installment {number}**")
                        amounts.append(st.number_input(
                            "Amount", min_value=0.0,
                            value=float(original[f"Installment {number} Amount"]),
                            step=1000.0,
                            key=f"edit_{edit_id}_i{number}_amount_{ui_reset_version}",
                        ))
                        dates.append(st.date_input(
                            "Due Date",
                            value=as_date(original[f"Installment {number} Due Date"]) or date.today(),
                            key=f"edit_{edit_id}_i{number}_due_{ui_reset_version}",
                        ))
                        paid_amounts.append(st.number_input(
                            "Paid Amount", min_value=0.0,
                            value=float(original[f"Installment {number} Paid Amount"]),
                            step=1000.0,
                            key=f"edit_{edit_id}_i{number}_paid_{ui_reset_version}",
                        ))
                edit_submit = st.form_submit_button("💾 Update Student Record")
            if edit_submit:
                errors = validate_installments(
                    edit_total, edit_count, amounts, dates, paid_amounts
                )
                phone_digits, emergency_digits = clean_digits(edit_phone), clean_digits(edit_emergency)
                if not edit_name.strip() or edit_total <= 0:
                    errors.append("Full Name and Total Fee are required.")
                if not valid_local_phone(edit_phone):
                    errors.append("Phone Number must contain exactly 10 digits.")
                if not valid_local_phone(edit_emergency, optional=True):
                    errors.append("Emergency Phone Number must be empty or contain exactly 10 digits.")
                if emergency_digits and emergency_digits == phone_digits and not same_phone_confirm:
                    errors.append("Confirm before using the same student and emergency phone number.")
                if edit_email and "@" not in edit_email:
                    errors.append("Email address is invalid.")
                if errors:
                    for error in dict.fromkeys(errors):
                        st.error(error)
                else:
                    index = source_df[source_df["Student ID"].astype(str) == edit_id].index[0]
                    before_record = source_df.loc[index].to_dict()
                    updates = {
                        "Student Name": edit_name.strip(), "Gender": edit_gender,
                        "Email": edit_email.strip(), "Department": edit_department,
                        "Batch": edit_batch, "Education": edit_education,
                        "Domain": edit_domain,
                        "Phone Number": phone_digits, "Emergency Phone Number": emergency_digits,
                        "Total Fee": edit_total, "Number of Installments": edit_count,
                        "Follow-up Status": edit_follow, "Remarks": edit_remarks.strip(),
                    }
                    for column, value in updates.items():
                        source_df.at[index, column] = value
                    for number in range(1, 4):
                        active = number <= edit_count
                        source_df.at[index, f"Installment {number} Amount"] = (
                            amounts[number - 1] if active else 0
                        )
                        source_df.at[index, f"Installment {number} Due Date"] = (
                            dates[number - 1].isoformat() if active else ""
                        )
                        source_df.at[index, f"Installment {number} Paid Amount"] = (
                            paid_amounts[number - 1] if active else 0
                        )
                    st.session_state.df = calculate_metrics(source_df).reset_index(drop=True)
                    persist_session_students()
                    after_record = st.session_state.df[
                        st.session_state.df["Student ID"].astype(str) == edit_id
                    ].iloc[0].to_dict()
                    record_activity("Edit", before=before_record, after=after_record)
                    clear_filters()
                    st.session_state.flash_message = f"Record for {edit_name.strip()} updated."
                    st.rerun()

        elif operation == "🗑️ Delete Student" and not source_df.empty:
            st.subheader("🗑️ Delete Student")
            delete_options = (
                source_df["Student ID"].astype(str) + " - " + source_df["Student Name"].astype(str)
            ).tolist()
            selected_delete = st.selectbox(
                "Select Student",
                delete_options,
                key=f"delete_student_{ui_reset_version}",
            )
            delete_id = selected_delete.split(" - ", 1)[0]
            deleted_record = source_df[
                source_df["Student ID"].astype(str) == delete_id
            ].iloc[0].to_dict()
            delete_confirm = st.checkbox(
                "I confirm that I want to delete this student record.",
                key=f"delete_confirm_{ui_reset_version}",
            )
            if st.button(
                "🗑️ Delete Student",
                disabled=not delete_confirm,
                key=f"delete_button_{ui_reset_version}",
            ):
                st.session_state.df = source_df[
                    source_df["Student ID"].astype(str) != delete_id
                ].reset_index(drop=True)
                deleted, database_error = delete_student_from_mongodb(delete_id)
                st.session_state.database_connected = deleted
                if not deleted:
                    st.session_state.database_warning = database_error
                record_activity("Delete", before=deleted_record)
                clear_filters()
                st.session_state.flash_message = "Student record deleted successfully."
                st.rerun()
        else:
            st.info(
                "No students are available. Add a student first before using "
                "Edit or Delete."
            )

with tabs[5]:
    st.subheader("📥 Download Reports")
    latest = source_df.copy()
    all_installments = installment_rows(latest)
    reports = {
        "Full Student Report": latest,
        "Defaulter Report": latest[latest["Payment Status"] != "Paid"],
        "High Risk Report": latest[latest["Risk Level"] == "High Risk"],
        "Installment Report": all_installments,
        "Overdue Installment Report": all_installments[
            all_installments["Installment Status"] == "Overdue"
        ],
        "Domain-wise Pending Summary": latest.groupby("Domain", as_index=False)[
            "Pending Amount"
        ].sum().sort_values("Pending Amount", ascending=False),
    }
    if st.session_state.role == "Admin":
        reports["Email Reminder History"] = pd.DataFrame(st.session_state.email_log)
    reports["Student Activity History"] = pd.DataFrame(st.session_state.activity_log)
    report_columns = st.columns(3)
    for index, (name, report) in enumerate(reports.items()):
        with report_columns[index % 3]:
            st.markdown(f'<div class="card"><h4>{name}</h4><p>{len(report)} rows</p></div>',
                        unsafe_allow_html=True)
            st.download_button(
                f"Download {name} CSV",
                report.to_csv(index=False).encode("utf-8"),
                f"{name.lower().replace(' ', '_').replace('-', '_')}.csv",
                "text/csv",
                key=f"report_{index}",
            )

with tabs[6]:
    st.subheader("🕘 Student Record Activity History")
    st.caption(
        "Tracks student records added, edited, or deleted during this application session."
    )
    activity_df = pd.DataFrame(st.session_state.activity_log)
    if activity_df.empty:
        st.info("No student record changes have been made in this session.")
    else:
        h1, h2, h3, h4 = st.columns(4)
        h1.metric("Total Changes", len(activity_df))
        h2.metric("Added", int((activity_df["Action"] == "Add").sum()))
        h3.metric("Edited", int((activity_df["Action"] == "Edit").sum()))
        h4.metric("Deleted", int((activity_df["Action"] == "Delete").sum()))

        filter_col1, filter_col2, filter_col3 = st.columns(3)
        action_filter = filter_col1.multiselect(
            "Action", ["Add", "Edit", "Delete"], key="history_action_filter"
        )
        user_filter = filter_col2.multiselect(
            "Changed By",
            sorted(activity_df["Changed By"].dropna().astype(str).unique()),
            key="history_user_filter",
        )
        history_search = filter_col3.text_input(
            "Search Student ID or Name", key="history_search"
        )

        shown_activity = activity_df.copy()
        if action_filter:
            shown_activity = shown_activity[
                shown_activity["Action"].isin(action_filter)
            ]
        if user_filter:
            shown_activity = shown_activity[
                shown_activity["Changed By"].isin(user_filter)
            ]
        if history_search.strip():
            query = history_search.strip()
            shown_activity = shown_activity[
                shown_activity["Student ID"].astype(str).str.contains(
                    query, case=False, na=False
                )
                | shown_activity["Student Name"].astype(str).str.contains(
                    query, case=False, na=False
                )
            ]
        shown_activity = shown_activity.sort_values(
            "Timestamp", ascending=False
        ).reset_index(drop=True)

        if shown_activity.empty:
            st.info("No activity records match the selected filters.")
        else:
            st.dataframe(
                shown_activity[[
                    "Timestamp", "Action", "Student ID", "Student Name",
                    "Changed By", "Role", "Changed Fields",
                ]],
                width="stretch",
                hide_index=True,
            )
            activity_options = [
                f"{row['Timestamp']} | {row['Action']} | "
                f"{row['Student ID']} - {row['Student Name']}"
                for _, row in shown_activity.iterrows()
            ]
            selected_activity = st.selectbox(
                "View Change Details",
                activity_options,
                key="history_detail_selector",
            )
            selected_index = activity_options.index(selected_activity)
            selected_row = shown_activity.iloc[selected_index]
            detail_col1, detail_col2 = st.columns(2)
            with detail_col1:
                st.markdown("#### Before")
                before_detail = json.loads(selected_row["Before"] or "{}")
                if before_detail:
                    st.json(before_detail)
                else:
                    st.info("No previous record—this student was added.")
            with detail_col2:
                st.markdown("#### After")
                after_detail = json.loads(selected_row["After"] or "{}")
                if after_detail:
                    st.json(after_detail)
                else:
                    st.info("No remaining record—this student was deleted.")

        st.download_button(
            "Download Activity History CSV",
            data=shown_activity.to_csv(index=False).encode("utf-8-sig"),
            file_name="student_activity_history.csv",
            mime="text/csv",
            key="download_activity_history",
        )

st.markdown("---")
st.caption(
    "© 2026 LearnSkillX · Smart Fee Defaulter Analytics Dashboard · "
    "Email reminders use Gmail SMTP with a secure Google App Password."
)
