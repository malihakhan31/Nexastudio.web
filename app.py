"""
NexaStudio - Single-File Flask Application
==========================================
Run:  pip install flask && python app.py
Then: open http://localhost:5000
"""

from flask import Flask, render_template_string, request, redirect, url_for, session, flash, jsonify
import re

app = Flask(__name__)
app.secret_key = "nexastudio-secret-2025"  # Change this in production!

# ─────────────────────────────────────────────────────────────────────────────
#  In-memory "database" (replace with SQLite / PostgreSQL for production)
# ─────────────────────────────────────────────────────────────────────────────
users = {}          # { username: { password, email, full_name } }
messages = []       # contact form submissions

# ─────────────────────────────────────────────────────────────────────────────
#  Shared CSS (all pages)
# ─────────────────────────────────────────────────────────────────────────────
STYLE_CSS = """
/* RESET */
* { margin:0; padding:0; box-sizing:border-box; }

/* BODY */
body {
  font-family: 'DM Sans', sans-serif;
  background: #0f0f1a;
  color: #fff;
}

/* NAVBAR */
nav {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 18px 40px;
  background: rgba(0,0,0,0.7);
  position: sticky;
  top: 0;
  z-index: 100;
  backdrop-filter: blur(8px);
}
.logo { font-weight:800; font-size:1.4rem; }
.logo span { color:#6c63ff; }
.nav-links { display:flex; list-style:none; gap:25px; }
.nav-links a { text-decoration:none; color:#ccc; transition:0.3s; }
.nav-links a:hover, .nav-links a.active { color:#fff; }
.nav-cta {
  background:#6c63ff; color:#fff !important;
  padding:8px 18px; border-radius:6px; text-decoration:none;
}

/* SECTION */
.section { padding:80px 10%; }

/* BUTTONS */
.btn-primary {
  background:#6c63ff; color:#fff; padding:12px 22px;
  border:none; border-radius:6px; text-decoration:none; margin-right:10px;
  cursor:pointer; font-size:1rem; transition:0.3s;
}
.btn-primary:hover { background:#574bff; }
.btn-outline {
  border:1px solid #fff; padding:12px 22px;
  border-radius:6px; text-decoration:none; color:#fff; transition:0.3s;
}
.btn-outline:hover { background:rgba(255,255,255,0.1); }

/* FLASH MESSAGES */
.flash { padding:12px 20px; border-radius:8px; margin:10px 40px; font-size:.9rem; }
.flash.success { background:#1a3a1a; border:1px solid #2ecc71; color:#2ecc71; }
.flash.error   { background:#3a1a1a; border:1px solid #e74c3c; color:#e74c3c; }
.flash.info    { background:#1a1a3a; border:1px solid #6c63ff; color:#6c63ff; }

@media (max-width:768px) {
  nav { flex-direction:column; gap:10px; }
  .services-grid, .gallery-grid, .team-grid, .contact-grid { grid-template-columns:1fr; }
}
"""

HOME_CSS = """
.hero {
  height:90vh; display:flex; flex-direction:column;
  justify-content:center; align-items:center;
  background:linear-gradient(135deg,#1a1a2e,#16213e);
  text-align:center; padding:20px;
}
.hero h1 { font-size:3.2rem; font-weight:800; }
.hero h1 span { color:#6c63ff; }
.hero p { margin:20px 0; color:#aaa; max-width:500px; }
.hero-btns { margin-top:20px; }
.stats { display:flex; justify-content:space-around; padding:50px 10%; background:#111; text-align:center; }
.stat h3 { font-size:2rem; color:#6c63ff; }
.stat p { color:#aaa; }
.home-services { padding:80px 10%; text-align:center; }
.home-services h2 { font-size:2.5rem; }
.home-services .sub { color:#aaa; margin-bottom:40px; }
.services-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:25px; }
.service-box { background:#1a1a2e; padding:25px; border-radius:12px; transition:0.3s; }
.service-box:hover { transform:translateY(-8px); }
.service-box p { color:#aaa; }
.cta { text-align:center; padding:80px 20px; background:linear-gradient(135deg,#6c63ff,#00d4aa); }
.cta h2 { font-size:2rem; margin-bottom:10px; }
.cta p { margin-bottom:20px; }
footer { text-align:center; padding:20px; background:#000; color:#666; }
@media (max-width:768px) {
  .stats { flex-direction:column; gap:20px; }
  .services-grid { grid-template-columns:1fr; }
  .hero h1 { font-size:2.2rem; }
}
"""

ABOUT_CSS = """
.about-hero { display:grid; grid-template-columns:1fr 1fr; gap:50px; align-items:center; }
.about-text h2 { font-size:2.5rem; margin-bottom:15px; }
.about-text p { color:#bbb; line-height:1.6; margin-bottom:15px; }
.about-image { display:flex; justify-content:center; }
.img-box {
  width:250px; height:250px;
  background:linear-gradient(135deg,#6c63ff,#00d4aa);
  border-radius:20px; display:flex; align-items:center;
  justify-content:center; font-size:3rem;
}
.team-section { text-align:center; margin-top:60px; }
.team-title { font-size:2rem; margin-bottom:30px; }
.team-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:25px; }
.team-card { background:#1a1a2e; padding:25px; border-radius:12px; transition:0.3s; }
.team-card:hover { transform:translateY(-8px); }
.avatar { font-size:2rem; margin-bottom:10px; }
.team-card p { color:#aaa; font-size:.9rem; }
.section { background:transparent; }
@media (max-width:992px) {
  .about-hero { grid-template-columns:1fr; text-align:center; }
  .team-grid { grid-template-columns:repeat(2,1fr); }
}
@media (max-width:600px) { .team-grid { grid-template-columns:1fr; } }
"""

SERVICES_CSS = """
.section-title { font-size:2.5rem; margin-bottom:10px; }
.section-sub { color:#aaa; margin-bottom:40px; }
.services-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:25px; }
.service-card { background:#1a1a2e; padding:30px; border-radius:14px; transition:0.35s; position:relative; overflow:hidden; }
.service-card:hover { transform:translateY(-10px); box-shadow:0 15px 40px rgba(0,0,0,0.4); }
.icon { font-size:2rem; margin-bottom:15px; }
.service-card h3 { margin-bottom:10px; }
.service-card p { color:#aaa; font-size:.9rem; line-height:1.5; }
.service-price { margin-top:20px; color:#6c63ff; font-weight:bold; }
@media (max-width:992px) { .services-grid { grid-template-columns:repeat(2,1fr); } }
@media (max-width:600px)  { .services-grid { grid-template-columns:1fr; } }
"""

GALLERY_CSS = """
.gallery-title { font-size:2.5rem; margin-bottom:10px; }
.gallery-sub { color:#aaa; margin-bottom:40px; }
.gallery-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:25px; }
.gallery-item { height:220px; border-radius:12px; position:relative; overflow:hidden; cursor:pointer; background:linear-gradient(135deg,#1a1a2e,#0f3460); transition:0.4s; }
.gallery-item img { width:100%; height:100%; object-fit:cover; }
.gallery-item:hover { transform:scale(1.04); }
.overlay { position:absolute; bottom:0; width:100%; padding:20px; background:linear-gradient(transparent,rgba(0,0,0,.8)); color:#fff; opacity:0; transition:0.4s; }
.gallery-item:hover .overlay { opacity:1; }
.overlay h3 { margin:0; font-size:1.2rem; }
.overlay p { font-size:.85rem; color:#ccc; }
@media (max-width:992px) { .gallery-grid { grid-template-columns:repeat(2,1fr); } }
@media (max-width:600px)  { .gallery-grid { grid-template-columns:1fr; } }
"""

CONTACT_CSS = """
.contact-grid { display:grid; grid-template-columns:1fr 1fr; gap:50px; align-items:center; }
.contact-info h2 { font-size:2.2rem; margin-bottom:10px; }
.contact-info p { color:#aaa; margin-bottom:25px; }
.info-item { display:flex; align-items:center; gap:12px; margin-bottom:15px; font-size:.95rem; }
.contact-form { background:#1a1a2e; padding:30px; border-radius:12px; box-shadow:0 10px 30px rgba(0,0,0,.3); }
.row { display:flex; gap:10px; }
.row input { width:100%; }
.contact-form input,
.contact-form textarea,
.contact-form select {
  width:100%; padding:12px; margin-bottom:15px;
  border-radius:6px; border:1px solid transparent;
  background:#0f0f1a; color:#fff; outline:none; transition:0.3s;
}
.contact-form input:focus,
.contact-form textarea:focus,
.contact-form select:focus { border:1px solid #6c63ff; }
textarea { min-height:120px; resize:none; }
.contact-form button { background:#6c63ff; color:#fff; padding:14px; border:none; border-radius:6px; cursor:pointer; transition:0.3s; font-weight:500; width:100%; font-size:1rem; }
.contact-form button:hover { background:#574bff; transform:translateY(-2px); }
@media (max-width:768px) { .contact-grid { grid-template-columns:1fr; } .row { flex-direction:column; } }
"""

AUTH_CSS = """
.auth-container { display:grid; grid-template-columns:1fr 1fr; height:100vh; }
.auth-left {
  background:linear-gradient(135deg,#6c63ff,#00d4aa);
  display:flex; flex-direction:column; justify-content:center;
  padding:60px; color:#fff;
}
.auth-left h1 { font-size:2.5rem; margin-bottom:15px; }
.auth-left p { max-width:400px; }
.auth-card { display:flex; flex-direction:column; justify-content:center; padding:40px; max-width:420px; margin:auto; }
.auth-card h2 { margin-bottom:5px; }
.sub { color:#aaa; margin-bottom:20px; }
.auth-card input {
  width:100%; padding:12px; margin-bottom:15px;
  border-radius:6px; border:1px solid transparent;
  background:#1a1a2e; color:#fff; outline:none; transition:0.3s;
}
.auth-card input:focus { border:1px solid #6c63ff; }
.auth-options { display:flex; justify-content:space-between; font-size:.85rem; margin-bottom:15px; }
.auth-options a { color:#6c63ff; text-decoration:none; }
.auth-card button { width:100%; padding:12px; background:#6c63ff; border:none; color:#fff; border-radius:6px; cursor:pointer; transition:0.3s; margin-top:10px; font-weight:500; font-size:1rem; }
.auth-card button:hover { background:#574bff; }
.switch { margin-top:15px; font-size:.9rem; }
.switch a { color:#6c63ff; text-decoration:none; }
.auth-card { animation:fadeIn .6s ease; }
@keyframes fadeIn { from{opacity:0;transform:translateY(15px)} to{opacity:1;transform:translateY(0)} }
@media (max-width:768px) { .auth-container { grid-template-columns:1fr; } .auth-left { display:none; } }
"""

# ─────────────────────────────────────────────────────────────────────────────
#  Base layout macro (shared nav + flash messages)
# ─────────────────────────────────────────────────────────────────────────────
def base(title, extra_css, content, active=""):
    """Wrap page content in the full HTML shell."""
    active_home    = 'class="active"' if active == "home"    else ""
    active_about   = 'class="active"' if active == "about"   else ""
    active_services= 'class="active"' if active == "services"else ""
    active_gallery = 'class="active"' if active == "gallery" else ""
    active_contact = 'class="active"' if active == "contact" else ""

    user_link = (
        f'<a href="/logout" class="nav-cta">Sign Out ({session["username"]})</a>'
        if "username" in session
        else '<a href="/login" class="nav-cta">Sign In</a>'
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title} – NexaStudio</title>
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700;800&display=swap" rel="stylesheet">
  <style>
{STYLE_CSS}
{extra_css}
  </style>
</head>
<body>

<nav>
  <div class="logo">Nexa<span>Studio</span></div>
  <ul class="nav-links">
    <li><a href="/" {active_home}>Home</a></li>
    <li><a href="/about" {active_about}>About</a></li>
    <li><a href="/services" {active_services}>Services</a></li>
    <li><a href="/gallery" {active_gallery}>Gallery</a></li>
    <li><a href="/contact" {active_contact}>Contact</a></li>
  </ul>
  {user_link}
</nav>

{{% with messages = get_flashed_messages(with_categories=true) %}}
  {{% if messages %}}
    {{% for cat, msg in messages %}}
      <div class="flash {{{{ cat }}}}">{{{{ msg }}}}</div>
    {{% endfor %}}
  {{% endif %}}
{{% endwith %}}

{content}

</body>
</html>"""


# ─────────────────────────────────────────────────────────────────────────────
#  Routes
# ─────────────────────────────────────────────────────────────────────────────

@app.route("/")
def home():
    page = base("Home", HOME_CSS, """
<section class="hero">
  <h1>We Build <span>Digital Experiences</span></h1>
  <p>Creative agency crafting modern, high-performance websites and apps.</p>
  <div class="hero-btns">
    <a href="/services" class="btn-primary">Explore Services</a>
    <a href="/contact" class="btn-outline">Get In Touch</a>
  </div>
</section>

<section class="stats">
  <div class="stat"><h3>240+</h3><p>Projects</p></div>
  <div class="stat"><h3>98%</h3><p>Satisfaction</p></div>
  <div class="stat"><h3>12+</h3><p>Years</p></div>
  <div class="stat"><h3>40+</h3><p>Team Members</p></div>
</section>

<section class="home-services">
  <h2>Our Services</h2>
  <p class="sub">What we can do for you</p>
  <div class="services-grid">
    <div class="service-box"><h3>UI/UX Design</h3><p>Modern and user-friendly interfaces.</p></div>
    <div class="service-box"><h3>Web Development</h3><p>Fast and scalable websites.</p></div>
    <div class="service-box"><h3>Mobile Apps</h3><p>iOS &amp; Android applications.</p></div>
  </div>
</section>

<section class="cta">
  <h2>Have a project in mind?</h2>
  <p>Let's build something amazing together.</p>
  <a href="/contact" class="btn-primary">Start a Project</a>
</section>

<footer><p>© 2025 NexaStudio. All rights reserved.</p></footer>
""", active="home")
    return render_template_string(page)


@app.route("/about")
def about():
    page = base("About", ABOUT_CSS, """
<section class="section about-hero">
  <div class="about-text">
    <h2>About NexaStudio</h2>
    <p>NexaStudio was founded in 2012 with a passion for building meaningful digital experiences.
       We combine creativity, technology, and strategy to deliver products that truly stand out.</p>
    <p>From startups to enterprises, we help brands grow through design, development, and innovation.</p>
  </div>
  <div class="about-image"><div class="img-box">🏢</div></div>
</section>

<section class="section team-section">
  <h2 class="team-title">Meet Our Team</h2>
  <div class="team-grid">
    <div class="team-card"><div class="avatar">👤</div><h4>Aiden Carter</h4><p>Founder &amp; CEO</p></div>
    <div class="team-card"><div class="avatar">👤</div><h4>Sofia Reyes</h4><p>Head of Design</p></div>
    <div class="team-card"><div class="avatar">👤</div><h4>Marcus Lin</h4><p>Lead Engineer</p></div>
    <div class="team-card"><div class="avatar">👤</div><h4>Priya Nair</h4><p>Strategy Director</p></div>
  </div>
</section>
""", active="about")
    return render_template_string(page)


@app.route("/services")
def services():
    page = base("Services", SERVICES_CSS, """
<section class="section">
  <h2 class="section-title">Our Services</h2>
  <p class="section-sub">Solutions designed for modern businesses.</p>
  <div class="services-grid">
    <div class="service-card"><div class="icon">🎨</div><h3>UI/UX Design</h3><p>Beautiful and intuitive interfaces focused on user experience.</p><div class="service-price">$2400 / project</div></div>
    <div class="service-card"><div class="icon">💻</div><h3>Web Development</h3><p>Fast, scalable websites built with modern technologies.</p><div class="service-price">$4800 / project</div></div>
    <div class="service-card"><div class="icon">📱</div><h3>Mobile Apps</h3><p>Cross-platform mobile apps with seamless performance.</p><div class="service-price">$6500 / project</div></div>
    <div class="service-card"><div class="icon">🚀</div><h3>Brand Identity</h3><p>Strong branding that connects with your audience.</p><div class="service-price">$1800 / project</div></div>
    <div class="service-card"><div class="icon">📊</div><h3>SEO &amp; Analytics</h3><p>Grow your presence with data-driven strategies.</p><div class="service-price">$1200 / month</div></div>
    <div class="service-card"><div class="icon">☁️</div><h3>Cloud &amp; DevOps</h3><p>Reliable infrastructure and deployment pipelines.</p><div class="service-price">$2200 / month</div></div>
  </div>
</section>
""", active="services")
    return render_template_string(page)


@app.route("/gallery")
def gallery():
    page = base("Gallery", GALLERY_CSS, """
<section class="section">
  <h2 class="gallery-title">Our Work</h2>
  <p class="gallery-sub">A selection of projects we've crafted.</p>
  <div class="gallery-grid">
    <div class="gallery-item">
      <img src="https://miro.medium.com/v2/resize:fit:700/1*j0gjLpN1aaHuRowTKgr6yQ.jpeg" alt="NovaTech">
      <div class="overlay"><h3>NovaTech</h3><p>Web App</p></div>
    </div>
    <div class="gallery-item">
      <img src="https://img.freepik.com/free-vector/landing-page-template-second-hand-fashion-store_52683-109215.jpg" alt="Lumière">
      <div class="overlay"><h3>Lumière</h3><p>E-Commerce</p></div>
    </div>
    <div class="gallery-item">
      <img src="https://img.freepik.com/free-vector/app-development-banner_33099-1720.jpg" alt="Stride">
      <div class="overlay"><h3>Stride</h3><p>Mobile App</p></div>
    </div>
    <div class="gallery-item">
      <img src="https://cdn.dribbble.com/userupload/13281883/file/original-9236161ab464cdb85ce3e5032ea81ee3.png?format=webp&resize=400x300&vertical=center" alt="Aura Music">
      <div class="overlay"><h3>Aura Music</h3><p>Streaming</p></div>
    </div>
    <div class="gallery-item">
      <img src="https://market-resized.envatousercontent.com/themeforest.net/files/771297545/Aasha%20-%20590X300%20Banner.__large_preview.jpg?auto=format&q=94&cf_fit=crop&gravity=top&h=8000&w=590&s=7117fdd475acd37055fc8682b9217a5de0a7be91a9f6ab443dbb988e2815620e" alt="GreenRoot">
      <div class="overlay"><h3>GreenRoot</h3><p>NGO Website</p></div>
    </div>
    <div class="gallery-item">
      <img src="https://www.currencytransfer.com/wp-content/uploads/2024/09/blog-post-image-fintech1-770x403.jpg" alt="Vaulted">
      <div class="overlay"><h3>Vaulted</h3><p>FinTech</p></div>
    </div>
  </div>
</section>
""", active="gallery")
    return render_template_string(page)


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        first  = request.form.get("first_name", "").strip()
        last   = request.form.get("last_name", "").strip()
        email  = request.form.get("email", "").strip()
        service= request.form.get("service", "").strip()
        message= request.form.get("message", "").strip()

        errors = []
        if not first:  errors.append("First name is required.")
        if not email or not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            errors.append("A valid email address is required.")
        if not message: errors.append("Message cannot be empty.")

        if errors:
            for e in errors:
                flash(e, "error")
        else:
            messages.append({
                "name": f"{first} {last}",
                "email": email,
                "service": service,
                "message": message,
            })
            flash("Message sent! We'll get back to you soon. 🎉", "success")
            return redirect(url_for("contact"))

    page = base("Contact", CONTACT_CSS, """
<section class="section">
  <div class="contact-grid">

    <div class="contact-info">
      <h2>Let's Talk 👋</h2>
      <p>Have a project in mind or just want to say hello? Fill out the form and we'll get back to you.</p>
      <div class="info-item"><span>📍</span><p>Karachi, Pakistan</p></div>
      <div class="info-item"><span>📧</span><p>hello@nexastudio.com</p></div>
      <div class="info-item"><span>📞</span><p>+92 300 1234567</p></div>
    </div>

    <form class="contact-form" method="POST" action="/contact">
      <div class="row">
        <input type="text"  name="first_name" placeholder="First Name" required>
        <input type="text"  name="last_name"  placeholder="Last Name" required>
      </div>
      <input type="email" name="email"      placeholder="Email Address" required>
      <select name="service">
        <option value="">Select Service</option>
        <option>Web Development</option>
        <option>UI/UX Design</option>
        <option>Mobile App</option>
        <option>Brand Identity</option>
        <option>SEO &amp; Analytics</option>
        <option>Cloud &amp; DevOps</option>
      </select>
      <textarea name="message" placeholder="Your Message..." required></textarea>
      <button type="submit">Send Message →</button>
    </form>

  </div>
</section>
""", active="contact")
    return render_template_string(page)


# ─────────────────────────────────────────────────────────────────────────────
#  Auth Routes
# ─────────────────────────────────────────────────────────────────────────────

@app.route("/login", methods=["GET", "POST"])
def login():
    if "username" in session:
        return redirect(url_for("home"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = users.get(username)
        if user and user["password"] == password:
            session["username"] = username
            flash(f"Welcome back, {username}! 👋", "success")
            return redirect(url_for("home"))
        else:
            flash("Invalid username or password.", "error")

    page = base("Login", AUTH_CSS, """
<div class="auth-container">

  <div class="auth-left">
    <h1>Welcome Back 👋</h1>
    <p>Sign in to continue building amazing digital experiences.</p>
  </div>

  <div class="auth-card">
    <h2>Login</h2>
    <p class="sub">Enter your credentials</p>
    <form method="POST" action="/login">
      <input type="text"     name="username" placeholder="Username" required>
      <input type="password" name="password" placeholder="Password" required>
      <div class="auth-options">
        <label><input type="checkbox"> Remember me</label>
        <a href="#">Forgot?</a>
      </div>
      <button type="submit">Sign In →</button>
    </form>
    <p class="switch">Don't have an account? <a href="/register">Register</a></p>
  </div>

</div>
""")
    return render_template_string(page)


@app.route("/register", methods=["GET", "POST"])
def register():
    if "username" in session:
        return redirect(url_for("home"))

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email     = request.form.get("email", "").strip()
        username  = request.form.get("username", "").strip()
        password  = request.form.get("password", "")
        agree     = request.form.get("agree")

        errors = []
        if not full_name: errors.append("Full name is required.")
        if not email or not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            errors.append("A valid email address is required.")
        if not username or len(username) < 3:
            errors.append("Username must be at least 3 characters.")
        if username in users:
            errors.append("That username is already taken.")
        if not password or len(password) < 6:
            errors.append("Password must be at least 6 characters.")
        if not agree:
            errors.append("You must agree to the Terms.")

        if errors:
            for e in errors:
                flash(e, "error")
        else:
            users[username] = {"password": password, "email": email, "full_name": full_name}
            session["username"] = username
            flash("Account created! Welcome to NexaStudio 🚀", "success")
            return redirect(url_for("home"))

    page = base("Register", AUTH_CSS, """
<div class="auth-container">

  <div class="auth-left">
    <h1>Join NexaStudio 🚀</h1>
    <p>Create your account and start building amazing digital products today.</p>
  </div>

  <div class="auth-card">
    <h2>Create Account</h2>
    <p class="sub">Fill in your details</p>
    <form method="POST" action="/register">
      <input type="text"     name="full_name" placeholder="Full Name"      required>
      <input type="email"    name="email"     placeholder="Email Address"  required>
      <input type="text"     name="username"  placeholder="Username"       required>
      <input type="password" name="password"  placeholder="Password"       required>
      <div class="auth-options">
        <label><input type="checkbox" name="agree"> I agree to Terms</label>
      </div>
      <button type="submit">Create Account →</button>
    </form>
    <p class="switch">Already have an account? <a href="/login">Login</a></p>
  </div>

</div>
""")
    return render_template_string(page)


@app.route("/logout")
def logout():
    username = session.pop("username", None)
    if username:
        flash("You've been signed out. See you soon! 👋", "info")
    return redirect(url_for("home"))


# ─────────────────────────────────────────────────────────────────────────────
#  API endpoint (bonus – returns contact messages as JSON)
# ─────────────────────────────────────────────────────────────────────────────
@app.route("/api/messages")
def api_messages():
    """Simple API endpoint — useful for testing the backend is working."""
    if "username" not in session:
        return jsonify({"error": "Unauthorised"}), 401
    return jsonify({"count": len(messages), "messages": messages})


# ─────────────────────────────────────────────────────────────────────────────
#  Entry point
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 50)
    print("  NexaStudio Flask App")
    print("  http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, port=5000)
