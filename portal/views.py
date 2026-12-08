import json
import logging
import os
from email.utils import parseaddr
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.conf import settings
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt

logger = logging.getLogger(__name__)

# Public course catalogue is static so the site does not need a database.
COURSES = [
    {"name": "Data Analyst", "description": "Learn Excel, SQL, Power BI and practical data analysis for business reporting."},
    {"name": "Data Science", "description": "Build data science foundations using Python, statistics and machine learning concepts."},
    {"name": "Python Programming", "description": "Learn Python from fundamentals to real-world programming projects."},
    {"name": "Python Full Stack", "description": "Build complete web applications with Python, Django, HTML, CSS and JavaScript."},
    {"name": "Java Programming", "description": "Develop strong Java programming skills with object-oriented concepts and projects."},
    {"name": "Java Full Stack", "description": "Learn Java, web development, databases and full-stack application development."},
    {"name": "MySQL", "description": "Design databases and write SQL queries for practical applications."},
    {"name": "Excel & Power BI", "description": "Create advanced spreadsheets, reports, dashboards and business insights."},
    {"name": "HTML, CSS & JavaScript", "description": "Create responsive, interactive websites from the ground up."},
    {"name": "React JS", "description": "Build modern component-based user interfaces with React."},
]


def _send_registration_email(details):
    api_key = os.getenv("RESEND_API_KEY", "").strip()
    from_email = os.getenv("FROM_EMAIL", "").strip()
    sender_address = parseaddr(from_email)[1]
    if not from_email or sender_address.lower().endswith(("@gmail.com", "@googlemail.com")):
        # Gmail addresses cannot be verified as sending domains in Resend.
        # Use Resend's test sender until the owner configures a verified domain.
        from_email = "Work2Win Technologies <onboarding@resend.dev>"
    if not api_key:
        logger.error("Registration email is unavailable: RESEND_API_KEY is missing.")
        return False, "missing_api_key"

    lines = [
        "A new enquiry was submitted on the Work2Win Technologies website.",
        "",
        f"Name: {details['name']}",
        f"Mobile number: {details['phone']}",
        f"WhatsApp number: {details['whatsapp'] or 'Not provided'}",
        f"Email: {details['email'] or 'Not provided'}",
        f"Course: {details['course'] or 'Not specified'}",
        "",
        "Message:",
        details["message"] or "No message provided.",
    ]
    payload = {
        "from": from_email,
        "to": [os.getenv("ADMIN_EMAIL", "work2wintechnologies@gmail.com")],
        "subject": f"Website enquiry from {details['name']}",
        "text": "\n".join(lines),
    }
    if details["email"]:
        payload["reply_to"] = details["email"]

    request = Request(
        "https://api.resend.com/emails",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "Work2WinWebsite/1.0",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=12) as response:
            return 200 <= response.status < 300, "" if 200 <= response.status < 300 else f"provider_http_{response.status}"
    except HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")[:500]
        logger.error("Registration email delivery failed (HTTP %s): %s", error.code, detail)
        if "error code: 1010" in detail.lower():
            return False, "cloudflare_1010"
        return False, f"provider_http_{error.code}"
    except (URLError, TimeoutError, OSError) as error:
        logger.error("Registration email delivery failed: %s", error)
        return False, "network_error"

def home(request):
    return render(request, "index.html", {
        "courses": COURSES,
        "announcement": None,
        "latest_review": None,
        "page_title": "Work2Win Technologies | IT Training Institute",
        "page_description": (
            "Work2Win Technologies offers professional IT training in Python, Python Full Stack, "
            "Java, Data Analytics, SQL, MySQL, Excel, Power BI and other industry-relevant technologies."
        ),
        "canonical_url": f"{settings.SITE_URL}/",
        "og_image": f"{settings.SITE_URL}/static/images/work2win-logo.jpeg",
    })


def announcement_list(request):
    return render(request, "announcements/list.html", {
        "posts": [],
        "page_title": "New Courses & Announcements | Work2Win Technologies",
        "page_description": "See course batch updates, new course announcements and institute news from Work2Win Technologies.",
        "canonical_url": f"{settings.SITE_URL}/announcements/",
        "og_image": f"{settings.SITE_URL}/static/images/work2win-logo.jpeg",
    })


def announcement_detail(request, announcement_id):
    raise Http404


def announcement_poster(request, announcement_id):
    raise Http404


def feedback_list(request):
    return render(request, "feedback/list.html", {
        "reviews": [],
        "page_title": "Student Feedback | Work2Win Technologies",
        "page_description": "Read student feedback about learning and training at Work2Win Technologies.",
        "canonical_url": f"{settings.SITE_URL}/student-feedback/",
        "og_image": f"{settings.SITE_URL}/static/images/work2win-logo.jpeg",
    })


def robots_txt(request):
    content = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /admin/\n"
        "Disallow: /api/\n"
        f"Sitemap: {settings.SITE_URL}/sitemap.xml\n"
    )
    return HttpResponse(content, content_type="text/plain; charset=utf-8")

@csrf_exempt
def public_registration(request):
    if request.method != "POST": return JsonResponse({"success": False, "message": "POST required."}, status=405)
    try: data = json.loads(request.body)
    except (TypeError, ValueError): return JsonResponse({"success": False, "message": "Please send valid details."}, status=400)
    if not isinstance(data, dict):
        return JsonResponse({"success": False, "message": "Please send valid details."}, status=400)
    clean = {key: str(data.get(key, "")).strip() for key in ("name", "phone", "whatsapp", "email", "course", "message")}
    clean["phone"] = clean["phone"] or clean["whatsapp"]
    errors = {}
    if len(clean["name"]) < 2: errors["name"] = "Enter your full name."
    if len(clean["phone"]) < 7 or len(clean["phone"]) > 25: errors["phone"] = "Enter a valid mobile number."
    if clean["whatsapp"] and (len(clean["whatsapp"]) < 7 or len(clean["whatsapp"]) > 25): errors["whatsapp"] = "Enter a valid WhatsApp number."
    if clean["email"]:
        try: validate_email(clean["email"])
        except ValidationError: errors["email"] = "Enter a valid email address."
    if len(clean["message"]) > 1000: errors["message"] = "Description must be 1,000 characters or fewer."
    if errors: return JsonResponse({"success": False, "message": "Please correct the highlighted fields.", "errors": errors}, status=400)
    email_sent, email_error = _send_registration_email(clean)
    if not email_sent:
        messages = {
            "missing_api_key": "Email is not configured on this deployment. Add RESEND_API_KEY in Vercel settings.",
            "cloudflare_1010": "Resend blocked this server request (Cloudflare 1010). The deployment may not include the latest email fix.",
            "provider_http_403": "Resend rejected this request. Check the API key permissions and sender configuration.",
            "provider_http_422": "Resend rejected the sender or recipient. Check FROM_EMAIL and ADMIN_EMAIL.",
            "network_error": "This server could not connect to Resend. Check the deployment's outbound network access.",
        }
        message = messages.get(email_error, f"Email delivery failed ({email_error}). Please contact us on WhatsApp or by email.")
        return JsonResponse({"success": False, "message": message, "code": email_error}, status=503)
    return JsonResponse({"success": True, "message": "Thanks! Your details were sent to Work2Win Technologies. We will contact you shortly."}, status=200)
