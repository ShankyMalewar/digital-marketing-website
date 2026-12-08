from app.schemas import AgentAction, KnowledgeChunk

COMPANY_PROFILE = {
    "name": "AR Digitals",
    "website": "https://www.ardigitals.co.in",
    "email": "ardigitalbranding@gmail.com",
    "phones": ["+91 81493 67027", "+91 72180 04929"],
    "address": "L-10, Nari Rd, near Buddha Vihar, Sugat Nagar, LIG Colony, Nari Village, Nagpur, Maharashtra 440014",
    "instagram": "https://www.instagram.com/ardigitals.in/",
    "whatsapp": "https://wa.me/918149367027",
    "linkedin": "https://www.linkedin.com/company/ardigitals-in/",
}

PRIMARY_ACTIONS = [
    AgentAction(label="Explore services", href="/#services"),
    AgentAction(label="View portfolio", href="/portfolio"),
    AgentAction(label="Apply for internship", href="/career/apply?type=internship"),
    AgentAction(label="Apply for jobs", href="/career/apply?type=employment"),
    AgentAction(label="Contact AR Digitals", href="/contact"),
    AgentAction(label="WhatsApp AR Digitals", href=COMPANY_PROFILE["whatsapp"]),
]

SERVICES = [
    {"title": "Social Media Marketing", "description": "Platform-ready campaigns that build awareness, engagement, and measurable brand demand.", "tags": ["strategy", "creative", "growth", "social media"]},
    {"title": "Google Ads Campaigns", "description": "High-intent paid campaigns built to capture demand and turn searches into enquiries.", "tags": ["paid ads", "performance", "growth", "google ads"]},
    {"title": "Branding and Graphic Design", "description": "Sharp visual systems, brand stories, and creative assets that make your brand memorable.", "tags": ["branding", "creative", "design", "strategy"]},
    {"title": "Website and SEO Growth", "description": "Search-friendly websites and funnels designed for clarity, trust, and conversion.", "tags": ["seo", "website", "web design", "growth"]},
    {"title": "Search Engine Optimisation", "description": "Technical and content direction that helps customers discover you when intent is highest.", "tags": ["seo", "content", "strategy"]},
    {"title": "Website Design", "description": "Premium web experiences that make your offer clear, credible, and easy to act on.", "tags": ["website", "web design", "branding", "creative"]},
    {"title": "Online Reputation Management", "description": "Trust-building profile, review, and reputation systems that make buyers feel confident.", "tags": ["reputation", "reviews", "trust", "branding"]},
    {"title": "Influencer Marketing", "description": "Creator-led visibility campaigns that put your offer in front of warmer audiences.", "tags": ["influencer", "creative", "growth"]},
]

PROJECTS = [
    {"title": "Switch to Digital Campaign", "category": "Social media awareness", "result": "Cross-platform visibility", "description": "A bold brand push built around switching to digital marketing and meeting customers where they spend attention.", "tags": ["social media", "awareness", "campaign"]},
    {"title": "Bridge the Gap Service System", "category": "Business-to-customer funnel", "result": "Customer connection plan", "description": "A service framework that connects business, offer, customers, content, ads, websites, and follow-up.", "tags": ["strategy", "funnels", "lead generation"]},
    {"title": "One Step Growth Solution", "category": "SEO and paid discovery", "result": "Higher competitor rank", "description": "A growth direction for brands that need to rank higher, look sharper, and move faster than competitors.", "tags": ["seo", "google ads", "growth"]},
    {"title": "Branding Skills Offer", "category": "Design and brand story", "result": "Premium brand recall", "description": "A visual identity and creative direction built to show what the audience knows, what the brand offers, and why it matters.", "tags": ["branding", "design", "identity"]},
    {"title": "Dikhega Tabhi Bikega", "category": "Brand visibility campaign", "result": "Brand story launch", "description": "A visibility-first campaign for brands that need stronger storytelling, better creatives, and more reasons for customers to buy.", "tags": ["brand story", "creative", "visibility"]},
]

REVIEWS = [
    {"name": "Premkiran Pawar", "role": "GreenHabits Technology", "quote": "A cleaner digital presence helped GreenHabits Technology communicate with more clarity, trust, and visibility.", "metric": "Technology brand visibility"},
    {"name": "Rohan Shinde", "role": "Vacationkart", "quote": "Vacationkart needed a sharper online identity for travel-led discovery, and the digital system made the brand easier to notice.", "metric": "Travel brand discovery"},
    {"name": "Digvijay Jaiswal", "role": "Tilt Restaurant", "quote": "Tilt Restaurant gained a stronger visual and content direction for showing up consistently across customer touchpoints.", "metric": "Restaurant content presence"},
    {"name": "Vikram Singh", "role": "Kingstar Agritech", "quote": "Kingstar Agritech used focused digital communication to make its brand story more professional, visible, and easy to understand.", "metric": "Agritech brand clarity"},
]


def build_knowledge_base() -> list[KnowledgeChunk]:
    chunks = [
        KnowledgeChunk(
            id="company-overview",
            title="Company overview",
            section="About",
            content="AR Digitals is a creative digital marketing agency helping businesses connect with customers through social media marketing, Google Ads, branding, websites, content, SEO, campaigns, and creative production.",
            href="/about",
            tags=["about", "company", "agency", "digital marketing"],
        ),
        KnowledgeChunk(
            id="contact-details",
            title="Contact details",
            section="Contact",
            content=f"Email {COMPANY_PROFILE['email']}. Phone {', '.join(COMPANY_PROFILE['phones'])}. Address: {COMPANY_PROFILE['address']}. WhatsApp: {COMPANY_PROFILE['whatsapp']}.",
            href="/contact",
            tags=["contact", "phone", "email", "address", "whatsapp", "location"],
        ),
        KnowledgeChunk(
            id="careers",
            title="Careers and internships",
            section="Career",
            content="AR Digitals is currently hiring for Video Editor and Graphic Designer roles. Internship applications are open for students and freshers interested in design, editing, social media, and branding.",
            href="/career",
            tags=["career", "job", "jobs", "internship", "resume", "video editor", "graphic designer"],
        ),
    ]

    for index, service in enumerate(SERVICES, start=1):
        chunks.append(KnowledgeChunk(id=f"service-{index}", title=service["title"], section="Services", content=f"{service['title']}: {service['description']}", href="/#services", tags=["services", *service["tags"]]))

    for project in PROJECTS:
        chunks.append(KnowledgeChunk(id=f"project-{project['title'].lower().replace(' ', '-')}", title=project["title"], section="Portfolio", content=f"{project['title']} is a {project['category']} project. Result: {project['result']}. {project['description']}", href="/portfolio", tags=["portfolio", "work", project["category"].lower(), *project["tags"]]))

    for review in REVIEWS:
        chunks.append(KnowledgeChunk(id=f"review-{review['name'].lower().replace(' ', '-')}", title=f"{review['role']} testimonial", section="Testimonials", content=f"{review['name']} from {review['role']}: {review['quote']} Metric: {review['metric']}.", href="/portfolio", tags=["testimonial", "review", review["role"].lower(), review["metric"].lower()]))

    return chunks


KNOWLEDGE_BASE = build_knowledge_base()
