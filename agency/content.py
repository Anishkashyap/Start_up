"""Edit the public agency details and sample work here before launch."""
import os

NAME = "Violetly"
EMAIL = os.getenv("CONTACT_EMAIL", "hello@example.com")
PHONE = "+1 202 555 0148"
SOCIALS = [
    ("Instagram", "https://www.instagram.com/", "instagram"),
    ("LinkedIn", "https://www.linkedin.com/", "linkedin"),
    ("X", "https://x.com/", "x"),
]
# Keys correspond to the quadrants of the service illustration sheet in site.css.
SERVICES = [
    ("code", "Website and App Development",
     "We build websites and web apps that work together. A customer can explore your services on a laptop, then book an appointment or track an order on their phone."),
    ("search", "Search Optimization",
     "We find out what your customers search for, fix pages that search engines miss and improve the answers visitors see when they arrive."),
    ("layers", "Digital Management",
     "We plan content, update your website and keep your business listings accurate. Each month, we show you which channels brought in enquiries."),
    ("chart", "Google AdSense",
     "We prepare your site for review and set up ad placements. Once ads are live, we compare earnings, page speed and readability to find the right layout."),
]
# Set image to an empty string to use the built-in placeholder.
PROJECTS = [
    {"name": "Yama", "type": "Travel", "image": "japan.svg",
     "description": "A trip planner with seasonal itineraries and a private tour enquiry form."},
    {"name": "Forma", "type": "Architecture", "image": "forma.svg",
     "description": "A residential portfolio organised by location, materials and building type."},
    {"name": "Orbit", "type": "Software", "image": "orbit.svg",
     "description": "A product launch page that walks teams through a demo before sign-up."},
]
# Starter text only. Review these policies against your actual business practices.
PAGES = {
    "About us": "We bring design, development and search marketing together. The same team that plans your launch looks after the site as your business changes.",
    "Blog": "Which page should you improve first? Look for a page with plenty of search impressions and few clicks. Compare the queries with the page title. Rewrite the title around the most useful answer on the page, then compare clicks over the next four weeks.",
    "Terms": "The designs shown here are illustrative concepts. Scope, pricing, ownership and delivery dates are agreed in a written proposal before work begins.",
    "Privacy": "When you request a call, we receive your name, phone number, email address and project details by email to arrange a conversation. This site uses a security cookie to protect the form. Contact us to request deletion of your enquiry.",
    "Refund Policy": "Booking an introductory call is free. For paid work, please refer to the cancellation and refund terms in your project agreement or email us with your project details.",
}

# The first entry is the prompt, followed by allowed enquiry categories.
WEBSITE_TYPES = [
    ("", "Choose a project type"),
    ("business", "Business website"),
    ("store", "Online store"),
    ("portfolio", "Portfolio"),
    ("landing", "Landing page"),
    ("booking", "Booking or appointment site"),
    ("blog", "Blog or publishing site"),
    ("app", "Custom web application"),
    ("redesign", "Existing website redesign"),
    ("marketing", "SEO, AdSense or ongoing management"),
    ("other", "Other / help me decide"),
]
