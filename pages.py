import os
import sqlite3
from contextlib import closing

from flask import Blueprint, redirect, render_template, request, url_for

pages = Blueprint("pages", __name__)

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.db")


def run_sql(sql, params=()):
    with closing(sqlite3.connect(DB_PATH)) as db, db:
        db.execute(sql, params)


run_sql("""CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    message TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
)""")

# Edit the text of your pages here: (title, description)
CONTENT = {
    "about": ("About Us", "Who we are and what we do.", [
        ("Our Story", "Driven by Technology. "
        "Inspired by Innovation.SKTech was established with a vision to bridge the gap between technology, business, and skills. We believe technology is more than just a tool – it is a powerful way to create opportunities, solve problems, and build a better future.Our journey is driven by a passion for innovation, continuous learning, and delivering quality solutions. We provide three core services: IT Services, Consulting Services, and IT Training Services.Through our IT services, we help businesses transform their ideas into digital solutions. Our consulting services guide organizations toward smarter technology decisions, while our training programs empower students and professionals with industry-relevant technical skills.At SKTech, we focus on building strong relationships, sharing knowledge, and creating meaningful results. We are continuously evolving to meet the changing needs of the digital world."),
        ("Our Mission", "Empowering Innovation. Delivering Excellence. Creating Opportunities.At SKTech, our mission is to deliver innovative IT solutions, provide expert consulting services, and offer industry-oriented training that empowers businesses and individuals to succeed in the digital world."
        "We are committed to:- Technology Excellence: Delivering reliable, efficient, and innovative IT solutions.- Business Growth: Helping organizations improve performance through smart technology and expert consulting.- Skill Development: Providing practical, industry-relevant training to students and professionals.- Continuous Innovation: Adopting modern technologies to create effective solutions.- Customer Satisfaction: Building long-term relationships through quality services and professional support."),
        ("Our Team", "Meet the People Behind SKTech. At SKTech, our team is our greatest strength. We are a group of passionate, dedicated, and skilled professionals committed to delivering innovative IT solutions, expert consulting, and quality training services. Our team brings together technical expertise, creative thinking, and industry knowledge to turn ideas into successful solutions."),
    ]),
    "projects": ("Our Projects", "A few things we have built.", [
        ("Smart Business Management System", "A smart business management platform designed to simplify daily business operations, manage information, track performance, and improve overall productivity."),
        ("AI-Powered Data Analytics System", "An intelligent analytics solution that processes business data, identifies important patterns, and generates meaningful insights to support better decision-making."),
        ("Online IT Training & Learning Platform", "An online learning platform designed to provide students with technical training, programming resources, practical exercises, and project-based learning opportunities."),
    ]),
    "services": ("Our Services", "How we can help you.", [
        ("IT Services", "Our IT Services Include : Web Development, App Development, Software Development, UI/UX Design, Data Analytics, AI & Machine Learning "),
        ("Consulting Services ", "Our Consulting Services Include: IT Consulting, Business Consulting, Digital Transformation, Software Consulting, Technology Strategy"),
        ("IT Training Services", "Our IT Training Services Include: Programming Training, Web Development, Full Stack Development Training, Data Analytics, Project Based Training"),
    ]),
    "contact": ("Contact Us", "Get in touch with us.", [
        ("Email", "sktech333@gmail.com"),
        ("Phone", "8446018987"),
        ("Location", "Rajarampuri,Kolhapur"),
    ]),
}


def show(name):
    title, subtitle, cards = CONTENT[name]
    return render_template("page.html", title=title, subtitle=subtitle, cards=cards)


@pages.route("/about")
def about():
    return show("about")


@pages.route("/projects")
def projects():
    return show("projects")


@pages.route("/services")
def services():
    return show("services")


@pages.route("/contact", methods=["GET", "POST"])
def contact():
    error = None
    form = {}
    if request.method == "POST":
        form = {k: request.form.get(k, "").strip() for k in ("name", "email", "message")}
        if not all(form.values()) or "@" not in form["email"]:
            error = "Please fill in all fields with a valid email."
        elif len(form["message"]) > 2000:
            error = "Message is too long (2000 characters maximum)."
        else:
            run_sql("INSERT INTO messages (name, email, message) VALUES (?, ?, ?)",
                    (form["name"], form["email"], form["message"]))
            return redirect(url_for("pages.contact", sent=1))

    title, subtitle, cards = CONTENT["contact"]
    return render_template("contact.html", title=title, subtitle=subtitle, cards=cards,
                           form=form, error=error, sent=request.args.get("sent"))
