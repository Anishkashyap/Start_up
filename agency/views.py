import logging
import re
from smtplib import SMTPException

from django import forms
from django.conf import settings
from django.contrib.staticfiles import finders
from django.core.mail import EmailMessage
from django.http import HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from . import content

logger = logging.getLogger(__name__)


class Booking(forms.Form):
    name = forms.CharField(max_length=100, widget=forms.TextInput(attrs={
        "placeholder": "Your full name", "autocomplete": "name",
    }))
    website_type = forms.ChoiceField(choices=content.WEBSITE_TYPES)
    phone = forms.CharField(max_length=25, widget=forms.TextInput(attrs={
        "type": "tel", "autocomplete": "tel", "placeholder": "+91 98765 43210",
        "pattern": r"\+?[0-9 \(\)\-]{7,25}", "title": "Enter 7 to 15 digits with optional country code",
    }))
    email = forms.EmailField(max_length=254, widget=forms.EmailInput(attrs={
        "placeholder": "you@company.com", "autocomplete": "email",
    }))
    details = forms.CharField(required=False, max_length=2000, widget=forms.Textarea(attrs={
        "rows": 4, "placeholder": "For example, I need a site for my clinic with online appointments, reminders and a map.",
    }))

    def clean_phone(self):
        phone = self.cleaned_data["phone"]
        if not re.fullmatch(r"\+?[0-9 ()-]+", phone) or not 7 <= len(re.sub(r"\D", "", phone)) <= 15:
            raise forms.ValidationError("Enter a phone number with 7 to 15 digits.")
        return phone


@require_http_methods(["GET", "HEAD", "POST"])
def home(request):
    form = Booking(request.POST if request.method == "POST" else None)
    status = 200
    if form.is_valid():
        data = form.cleaned_data
        address = data["email"]
        category = dict(content.WEBSITE_TYPES)[data["website_type"]]
        message = (
            f"Name: {data['name']}\nProject: {category}\n"
            f"Phone: {data['phone']}\nEmail: {address}\n\n"
            f"Project details:\n{data['details'] or 'No additional details'}"
        )
        try:
            if not settings.DEBUG and settings.EMAIL_BACKEND.endswith("smtp.EmailBackend"):
                if not settings.EMAIL_HOST or content.EMAIL.endswith("@example.com"):
                    raise ValueError("Missing mail configuration")
            sent = EmailMessage("New call request", message,
                                to=[content.EMAIL], reply_to=[address]).send()
            if not sent:
                raise OSError("Mail backend did not accept message")
        except (SMTPException, OSError, ValueError):
            logger.error("Booking delivery failed. Check SMTP configuration and availability.")
            form.add_error(None, "We couldn’t send your request. Please email us directly.")
            status = 503
        else:
            return HttpResponseRedirect(reverse("home") + "?sent=1#contact")

    projects = []
    for item in content.PROJECTS:
        path = "agency/" + item.get("image", "")
        projects.append({**item, "asset": path if item.get("image") and finders.find(path) else ""})
    return render(request, "home.html", {
        "brand": content.NAME, "email": content.EMAIL, "phone": content.PHONE,
        "services": content.SERVICES, "projects": projects, "pages": content.PAGES,
        "socials": content.SOCIALS, "form": form,
        "success": not form.is_bound and request.GET.get("sent") == "1",
    }, status=status)
